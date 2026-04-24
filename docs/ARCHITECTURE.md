# RoboForensics Architecture

## System Overview

RoboForensics is a production-grade system for intelligent fleet incident analysis using transformer-based deep learning.

```mermaid
graph TB
    subgraph "Robot Fleet"
        R1[Robot 1]
        R2[Robot 2]
        R3[Robot N]
    end
    
    subgraph "Data Pipeline"
        INGEST[Incident Ingestion]
        PREPROCESS[Data Preprocessing]
    end
    
    subgraph "ML Backend"
        MODEL[Transformer Encoder]
        EMBED[Embedding Generator]
        ANOMALY[Anomaly Detector]
    end
    
    subgraph "Storage"
        VECTOR[(Vector Database)]
        META[(Metadata Store)]
    end
    
    subgraph "API Layer"
        REST[REST API]
        WS[WebSocket Server]
    end
    
    subgraph "Frontend"
        DASH[Dashboard]
        ANALYSIS[Analysis Tools]
        SEARCH[Search Interface]
    end
    
    R1 --> INGEST
    R2 --> INGEST
    R3 --> INGEST
    
    INGEST --> PREPROCESS
    PREPROCESS --> MODEL
    
    MODEL --> EMBED
    MODEL --> ANOMALY
    
    EMBED --> VECTOR
    ANOMALY --> META
    
    VECTOR --> REST
    META --> REST
    
    REST --> DASH
    REST --> ANALYSIS
    REST --> SEARCH
    
    WS --> DASH
```

## Component Architecture

### 1. ML Model

**Transformer-Based Incident Embedding**

```mermaid
graph LR
    subgraph "Input"
        SENSOR[Sensor Data<br/>64-dim × seq_len]
        EVENT[Event Type]
    end
    
    subgraph "Encoder"
        PROJ[Input Projection]
        POS[Positional Encoding]
        TRANS1[Transformer Layer 1]
        TRANS2[Transformer Layer 2]
        TRANS6[Transformer Layer 6]
    end
    
    subgraph "Heads"
        POOL[CLS Token Pooling]
        EMB[Embedding Head<br/>128-dim]
        ANOM[Anomaly Head<br/>Binary]
    end
    
    SENSOR --> PROJ
    EVENT --> PROJ
    PROJ --> POS
    POS --> TRANS1
    TRANS1 --> TRANS2
    TRANS2 -.-> TRANS6
    
    TRANS6 --> POOL
    POOL --> EMB
    POOL --> ANOM
```

**Key Features:**
- 6-layer transformer encoder
- 8 attention heads per layer
- 256-dimensional hidden states
- 128-dimensional output embeddings
- Contrastive learning objective
- Dual-task: embedding + anomaly detection

### 2. Training Pipeline

```mermaid
graph TB
    DATA[Training Data<br/>1000+ incidents]
    LOADER[Data Loader<br/>batch_size=32]
    MODEL[Model]
    LOSS1[Contrastive Loss]
    LOSS2[Anomaly BCE Loss]
    OPT[AdamW Optimizer]
    SCHED[Cosine Scheduler]
    CKPT[Checkpoints]
    TB[TensorBoard]
    
    DATA --> LOADER
    LOADER --> MODEL
    MODEL --> LOSS1
    MODEL --> LOSS2
    LOSS1 --> OPT
    LOSS2 --> OPT
    OPT --> SCHED
    SCHED --> MODEL
    MODEL --> CKPT
    MODEL --> TB
```

**Training Process:**
1. Generate synthetic incident data with realistic sensor patterns
2. Batch loading with dynamic padding and masking
3. Forward pass: compute embeddings and anomaly scores
4. Loss computation:
   - Contrastive loss: pull similar incidents together, push dissimilar apart
   - Anomaly detection loss: binary classification
5. Backward pass with gradient clipping
6. Learning rate scheduling with warm restarts
7. Checkpoint best validation model

### 3. Inference API

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Model
    participant VectorDB
    
    Client->>API: POST /analyze
    API->>Model: Encode incident
    Model-->>API: Embedding + Anomaly Score
    API->>VectorDB: Search similar
    VectorDB-->>API: Top-K results
    API-->>Client: Analysis + Similar incidents
    
    Client->>API: WebSocket /ws
    API-->>Client: Connected
    loop Real-time monitoring
        API-->>Client: New incident notification
    end
```

**API Endpoints:**
- `POST /analyze` - Analyze new incident
- `POST /search` - Semantic search
- `GET /database/stats` - Fleet statistics
- `WebSocket /ws` - Real-time updates

### 4. Data Flow

```mermaid
graph LR
    subgraph "Incident Data"
        V[Velocity]
        A[Acceleration]
        M[Motor Currents]
        T[Temperature]
        B[Battery]
        IMU[IMU Sensors]
        D[Distance Sensors]
    end
    
    subgraph "Features"
        F[64-dim Feature Vector]
    end
    
    subgraph "Preprocessing"
        NORM[Normalization]
        PAD[Padding/Truncation]
        MASK[Masking]
    end
    
    subgraph "Model"
        ENC[Transformer Encoder]
        OUT[Embedding]
    end
    
    V --> F
    A --> F
    M --> F
    T --> F
    B --> F
    IMU --> F
    D --> F
    
    F --> NORM
    NORM --> PAD
    PAD --> MASK
    MASK --> ENC
    ENC --> OUT
```

**Sensor Features (64 dimensions):**
- **0-2**: Velocity (x, y, z) in m/s
- **3-5**: Acceleration (x, y, z) in m/s²
- **6-9**: Motor currents (4 motors) in A
- **10-14**: Temperatures (motors + battery) in °C
- **15**: Battery voltage in V
- **16-21**: IMU (gyro + accel) in rad/s, m/s²
- **22-29**: Distance sensors (8 directions) in m
- **30-63**: Additional sensors

## Deployment Architecture

```mermaid
graph TB
    subgraph "Load Balancer"
        LB[nginx]
    end
    
    subgraph "Frontend Tier"
        FE1[Frontend Container 1]
        FE2[Frontend Container 2]
    end
    
    subgraph "API Tier"
        API1[API Container 1<br/>+ GPU]
        API2[API Container 2<br/>+ GPU]
    end
    
    subgraph "Storage Tier"
        REDIS[(Redis Cache)]
        FAISS[(FAISS Index)]
        S3[(S3 Storage)]
    end
    
    LB --> FE1
    LB --> FE2
    
    FE1 --> API1
    FE2 --> API2
    
    API1 --> REDIS
    API2 --> REDIS
    
    API1 --> FAISS
    API2 --> FAISS
    
    API1 --> S3
    API2 --> S3
```

**Production Considerations:**
- Horizontal scaling for API tier
- GPU acceleration for inference
- Redis for caching embeddings
- FAISS for efficient vector search
- S3/blob storage for incident data
- Load balancing with health checks
- Monitoring and alerting

## Security

```mermaid
graph LR
    subgraph "Security Layers"
        AUTH[Authentication]
        RATE[Rate Limiting]
        VAL[Input Validation]
        ENC[Data Encryption]
        LOG[Audit Logging]
    end
    
    CLIENT[Client] --> AUTH
    AUTH --> RATE
    RATE --> VAL
    VAL --> API[API]
    API --> ENC
    ENC --> STORAGE[(Storage)]
    API --> LOG
```

**Security Features:**
- API key authentication
- Rate limiting per client
- Input validation and sanitization
- TLS/SSL encryption in transit
- Encrypted storage at rest
- Audit logging for all operations
- CORS policies
- SQL injection prevention
- XSS protection

## Performance Metrics

| Metric | Target | Actual |
|--------|--------|--------|
| Inference Latency (GPU) | < 50ms | ~10ms |
| Inference Latency (CPU) | < 200ms | ~50ms |
| API Throughput | 100 req/s | 100+ req/s |
| WebSocket Latency | < 10ms | < 5ms |
| Model Parameters | ~20M | ~15M |
| Embedding Dimension | 128 | 128 |
| Vector Search (10k incidents) | < 10ms | ~5ms |

## Monitoring

```mermaid
graph TB
    subgraph "Metrics Collection"
        APP[Application Metrics]
        SYS[System Metrics]
        MODEL_M[Model Metrics]
    end
    
    subgraph "Monitoring Stack"
        PROM[Prometheus]
        GRAF[Grafana]
        ALERT[Alertmanager]
    end
    
    subgraph "Logging"
        LOGS[Application Logs]
        ELK[ELK Stack]
    end
    
    APP --> PROM
    SYS --> PROM
    MODEL_M --> PROM
    
    PROM --> GRAF
    PROM --> ALERT
    
    LOGS --> ELK
```

**Monitored Metrics:**
- Request latency (p50, p95, p99)
- Error rate
- Throughput (requests/sec)
- Model inference time
- GPU utilization
- Memory usage
- Database query time
- WebSocket connections
- Anomaly detection rate
- Embedding quality (similarity distribution)

## Scaling Strategy

**Horizontal Scaling:**
- API containers behind load balancer
- Stateless design for easy replication
- Shared model weights via network storage
- Redis for distributed caching

**Vertical Scaling:**
- GPU acceleration for batch inference
- Larger models for improved accuracy
- More memory for larger vector databases

**Data Scaling:**
- FAISS for billion-scale vector search
- Sharded vector indices by robot fleet
- Incremental model updates
- Archive old incidents to cold storage
