"""
RoboForensics Inference Server

FastAPI server with WebSocket support for real-time incident analysis:
- Semantic search over incident embeddings
- Anomaly detection
- Real-time incident replay visualization
- Fleet-wide incident monitoring
"""

import os
import json
import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

import torch
import torch.nn.functional as F
import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

from model import create_model, IncidentEmbeddingModel

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global model and index
model: Optional[IncidentEmbeddingModel] = None
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Incident embedding database (in-memory for demo, use vector DB in production)
incident_database = {
    'embeddings': None,  # Tensor of shape [num_incidents, embedding_dim]
    'metadata': [],  # List of incident metadata dicts
}

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Client connected. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")

manager = ConnectionManager()

# FastAPI app
app = FastAPI(
    title="RoboForensics API",
    description="Intelligent Fleet Incident Replay & Semantic Search for Production Robotics",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class IncidentData(BaseModel):
    sensor_data: List[List[float]]
    event_type: Optional[int] = 0
    robot_id: Optional[str] = "unknown"
    timestamp: Optional[str] = None
    metadata: Optional[Dict] = {}


class SearchRequest(BaseModel):
    query_incident_id: str
    top_k: int = 10
    similarity_threshold: float = 0.5


class SearchResult(BaseModel):
    incident_id: str
    similarity_score: float
    event_type: int
    robot_id: str
    timestamp: str
    anomaly_score: float
    metadata: Dict


class AnalysisResponse(BaseModel):
    incident_id: str
    embedding: List[float]
    anomaly_score: float
    similar_incidents: List[SearchResult]
    analysis: Dict


# Load model
def load_model(checkpoint_path: str, config: Optional[Dict] = None):
    """Load trained model from checkpoint."""
    global model

    logger.info(f"Loading model from {checkpoint_path}")

    if os.path.exists(checkpoint_path):
        checkpoint = torch.load(checkpoint_path, map_location=device)

        # Extract config from checkpoint if not provided
        if config is None:
            checkpoint_config = checkpoint.get('config', {})
            config = {
                'input_dim': checkpoint_config.get('input_dim', 64),
                'd_model': checkpoint_config.get('d_model', 256),
                'num_heads': checkpoint_config.get('num_heads', 8),
                'num_layers': checkpoint_config.get('num_layers', 6),
                'embedding_dim': checkpoint_config.get('embedding_dim', 128),
                'pooling': 'cls'
            }
            logger.info(f"Using config from checkpoint: d_model={config['d_model']}, "
                       f"layers={config['num_layers']}, heads={config['num_heads']}")

        model = create_model(config)
        model.load_state_dict(checkpoint['model_state_dict'])
        logger.info(f"Loaded checkpoint from epoch {checkpoint.get('epoch', 'unknown')}")
    else:
        logger.warning(f"Checkpoint not found at {checkpoint_path}")
        # Use default config if no checkpoint
        if config is None:
            config = {
                'input_dim': 64,
                'd_model': 256,
                'num_heads': 8,
                'num_layers': 6,
                'embedding_dim': 128,
                'pooling': 'cls'
            }
        model = create_model(config)
        logger.warning("Using untrained model with default config")

    model = model.to(device)
    model.eval()

    logger.info("Model loaded successfully")


def load_incident_database(database_path: str):
    """Load pre-computed incident embeddings."""
    global incident_database

    db_file = Path(database_path)
    if db_file.exists():
        logger.info(f"Loading incident database from {database_path}")
        data = torch.load(database_path, map_location='cpu')
        incident_database['embeddings'] = data['embeddings']
        incident_database['metadata'] = data['metadata']
        logger.info(f"Loaded {len(incident_database['metadata'])} incidents")
    else:
        logger.warning(f"Database not found at {database_path}, starting with empty database")
        incident_database['embeddings'] = torch.empty(0, 128)
        incident_database['metadata'] = []


@torch.no_grad()
def encode_incident(incident_data: IncidentData) -> Dict:
    """Encode incident into embedding."""
    if model is None:
        raise ValueError("Model not loaded")

    # Validate input
    if not incident_data.sensor_data or len(incident_data.sensor_data) == 0:
        raise ValueError("sensor_data cannot be empty")

    sensor_array = np.array(incident_data.sensor_data)
    if sensor_array.ndim != 2:
        raise ValueError(f"sensor_data must be 2D array, got {sensor_array.ndim}D")

    if sensor_array.shape[1] != model.input_dim:
        raise ValueError(
            f"sensor_data must have {model.input_dim} features, got {sensor_array.shape[1]}"
        )

    # Prepare input
    sensor_data = torch.FloatTensor(sensor_array).unsqueeze(0).to(device)
    event_type = torch.LongTensor([incident_data.event_type]).to(device)

    # Create mask
    seq_len = sensor_data.shape[1]
    mask = torch.ones(1, seq_len).to(device)

    # Forward pass
    outputs = model(sensor_data, event_types=event_type, mask=mask)

    embedding = outputs['embeddings'][0].cpu().numpy()
    anomaly_score = outputs['anomaly_scores'][0].cpu().item()

    return {
        'embedding': embedding,
        'anomaly_score': anomaly_score
    }


def search_similar_incidents(query_embedding: np.ndarray, top_k: int = 10,
                            threshold: float = 0.5) -> List[Dict]:
    """Search for similar incidents using cosine similarity."""
    if incident_database['embeddings'] is None or len(incident_database['embeddings']) == 0:
        return []

    # Convert to tensor
    query_tensor = torch.FloatTensor(query_embedding).unsqueeze(0)
    db_embeddings = incident_database['embeddings']

    # Compute cosine similarity
    similarities = F.cosine_similarity(query_tensor, db_embeddings, dim=1)

    # Get top-k
    top_k = min(top_k, len(similarities))
    top_scores, top_indices = torch.topk(similarities, top_k)

    # Filter by threshold
    results = []
    for score, idx in zip(top_scores.tolist(), top_indices.tolist()):
        if score >= threshold:
            metadata = incident_database['metadata'][idx]
            results.append({
                'incident_id': metadata['incident_id'],
                'similarity_score': score,
                'event_type': metadata.get('event_type', 0),
                'robot_id': metadata.get('robot_id', 'unknown'),
                'timestamp': metadata.get('timestamp', ''),
                'anomaly_score': metadata.get('anomaly_score', 0.0),
                'metadata': metadata
            })

    return results


def add_to_database(incident_id: str, embedding: np.ndarray, metadata: Dict):
    """Add incident to database."""
    global incident_database

    # Convert to tensor
    emb_tensor = torch.FloatTensor(embedding).unsqueeze(0)

    # Add to database
    if incident_database['embeddings'] is None or len(incident_database['embeddings']) == 0:
        incident_database['embeddings'] = emb_tensor
    else:
        incident_database['embeddings'] = torch.cat([
            incident_database['embeddings'],
            emb_tensor
        ], dim=0)

    metadata['incident_id'] = incident_id
    incident_database['metadata'].append(metadata)

    logger.info(f"Added incident {incident_id} to database. Total: {len(incident_database['metadata'])}")


# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Initialize model and database on startup."""
    checkpoint_path = os.getenv('MODEL_CHECKPOINT', 'checkpoints/best_model.pt')
    database_path = os.getenv('INCIDENT_DATABASE', 'python/data/incident_database.pt')

    load_model(checkpoint_path)
    load_incident_database(database_path)


@app.get("/")
async def root():
    """API health check."""
    return {
        "status": "healthy",
        "service": "RoboForensics Inference API",
        "model_loaded": model is not None,
        "database_size": len(incident_database['metadata'])
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_incident(incident: IncidentData):
    """
    Analyze an incident: compute embedding, detect anomalies, find similar incidents.
    """
    try:
        # Generate incident ID
        incident_id = incident.metadata.get('incident_id', f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}")

        # Encode incident
        result = encode_incident(incident)
        embedding = result['embedding']
        anomaly_score = result['anomaly_score']

        # Search for similar incidents
        similar_incidents = search_similar_incidents(
            embedding,
            top_k=10,
            threshold=0.5
        )

        # Add to database
        metadata = {
            'event_type': incident.event_type,
            'robot_id': incident.robot_id,
            'timestamp': incident.timestamp or datetime.now().isoformat(),
            'anomaly_score': anomaly_score,
            **incident.metadata
        }
        add_to_database(incident_id, embedding, metadata)

        # Analysis summary
        analysis = {
            'is_anomaly': anomaly_score > 0.5,
            'anomaly_confidence': anomaly_score,
            'num_similar_incidents': len(similar_incidents),
            'most_similar_score': similar_incidents[0]['similarity_score'] if similar_incidents else 0.0,
            'recommendation': 'Investigate immediately' if anomaly_score > 0.8 else 'Monitor'
        }

        # Broadcast to connected clients
        await manager.broadcast({
            'type': 'new_incident',
            'incident_id': incident_id,
            'anomaly_score': anomaly_score,
            'timestamp': metadata['timestamp']
        })

        return AnalysisResponse(
            incident_id=incident_id,
            embedding=embedding.tolist(),
            anomaly_score=anomaly_score,
            similar_incidents=[SearchResult(**r) for r in similar_incidents],
            analysis=analysis
        )

    except ValueError as e:
        logger.warning(f"Invalid input data: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error analyzing incident: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/search", response_model=List[SearchResult])
async def search_incidents(request: SearchRequest):
    """
    Search for similar incidents by incident ID.
    """
    try:
        # Find query incident in database
        query_metadata = None
        query_idx = None

        for idx, metadata in enumerate(incident_database['metadata']):
            if metadata['incident_id'] == request.query_incident_id:
                query_metadata = metadata
                query_idx = idx
                break

        if query_idx is None:
            raise HTTPException(status_code=404, detail="Incident not found")

        # Get embedding
        query_embedding = incident_database['embeddings'][query_idx].numpy()

        # Search
        similar_incidents = search_similar_incidents(
            query_embedding,
            top_k=request.top_k,
            threshold=request.similarity_threshold
        )

        return [SearchResult(**r) for r in similar_incidents]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching incidents: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/database/stats")
async def database_stats():
    """Get database statistics."""
    if len(incident_database['metadata']) == 0:
        return {
            'total_incidents': 0,
            'event_type_distribution': {},
            'anomaly_rate': 0.0
        }

    # Compute stats
    event_types = {}
    anomaly_count = 0

    for metadata in incident_database['metadata']:
        event_type = metadata.get('event_type', 0)
        event_types[event_type] = event_types.get(event_type, 0) + 1

        if metadata.get('anomaly_score', 0.0) > 0.5:
            anomaly_count += 1

    return {
        'total_incidents': len(incident_database['metadata']),
        'event_type_distribution': event_types,
        'anomaly_rate': anomaly_count / len(incident_database['metadata']),
        'robots_monitored': len(set(m.get('robot_id', 'unknown') for m in incident_database['metadata']))
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time incident monitoring.

    Clients receive:
    - New incident notifications
    - Anomaly alerts
    - Fleet-wide statistics updates
    """
    await manager.connect(websocket)

    try:
        # Send initial stats
        stats = await database_stats()
        await websocket.send_json({
            'type': 'initial_stats',
            'data': stats
        })

        # Keep connection alive and handle client messages
        while True:
            data = await websocket.receive_json()

            # Handle client requests
            if data.get('type') == 'ping':
                await websocket.send_json({'type': 'pong'})

            elif data.get('type') == 'subscribe':
                # Client subscribes to specific robot or event type
                await websocket.send_json({
                    'type': 'subscribed',
                    'filters': data.get('filters', {})
                })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        manager.disconnect(websocket)


# Background task: simulate real-time incidents (for demo)
async def simulate_incidents():
    """Simulate incoming incidents for demo purposes."""
    while True:
        await asyncio.sleep(5)

        # Simulate incident
        incident_data = IncidentData(
            sensor_data=np.random.randn(100, 64).tolist(),
            event_type=np.random.randint(0, 10),
            robot_id=f"ROBOT-{np.random.randint(1, 6)}",
            timestamp=datetime.now().isoformat(),
            metadata={'simulated': True}
        )

        try:
            # Process incident
            result = encode_incident(incident_data)
            incident_id = f"SIM-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"

            # Broadcast
            await manager.broadcast({
                'type': 'simulated_incident',
                'incident_id': incident_id,
                'anomaly_score': result['anomaly_score'],
                'robot_id': incident_data.robot_id,
                'timestamp': incident_data.timestamp
            })

        except Exception as e:
            logger.error(f"Error simulating incident: {e}")


@app.on_event("startup")
async def start_background_tasks():
    """Start background tasks."""
    # Uncomment to enable incident simulation
    # asyncio.create_task(simulate_incidents())
    pass


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='RoboForensics Inference Server')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8000, help='Port to bind to')
    parser.add_argument('--checkpoint', type=str, default='checkpoints/best_model.pt',
                       help='Model checkpoint path')
    parser.add_argument('--database', type=str, default='python/data/incident_database.pt',
                       help='Incident database path')

    args = parser.parse_args()

    # Set environment variables
    os.environ['MODEL_CHECKPOINT'] = args.checkpoint
    os.environ['INCIDENT_DATABASE'] = args.database

    logger.info("=" * 80)
    logger.info("RoboForensics Inference Server")
    logger.info("=" * 80)
    logger.info(f"Host: {args.host}:{args.port}")
    logger.info(f"Model: {args.checkpoint}")
    logger.info(f"Database: {args.database}")
    logger.info("=" * 80)

    uvicorn.run(app, host=args.host, port=args.port)
