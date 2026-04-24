"""
Training script for RoboForensics Incident Embedding Model

Implements:
- Data loading from incident logs
- Training loop with contrastive learning
- Validation and checkpointing
- TensorBoard logging
- Learning rate scheduling
"""

import os
import json
import argparse
import logging
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
from torch.utils.tensorboard import SummaryWriter
import numpy as np
from tqdm import tqdm

from model import (
    IncidentEmbeddingModel,
    ContrastiveLoss,
    AnomalyDetectionLoss,
    create_model
)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class IncidentDataset(Dataset):
    """
    Dataset for robot incident logs.

    Each incident contains:
    - Time series sensor data (velocity, acceleration, motor currents, etc.)
    - Event type (collision, software error, hardware failure, etc.)
    - Anomaly label (0=normal, 1=anomaly)
    """

    def __init__(
        self,
        data_dir: str,
        seq_len: int = 512,
        input_dim: int = 64,
        transform: Optional[callable] = None
    ):
        self.data_dir = Path(data_dir)
        self.seq_len = seq_len
        self.input_dim = input_dim
        self.transform = transform

        # Load data
        self.incidents = self._load_incidents()
        logger.info(f"Loaded {len(self.incidents)} incidents from {data_dir}")

    def _load_incidents(self):
        """Load incident data from directory."""
        incidents = []

        # Try loading from preprocessed file
        preprocessed_file = self.data_dir / "preprocessed.pt"
        if preprocessed_file.exists():
            incidents = torch.load(preprocessed_file)
            return incidents

        # Otherwise, load individual incident files
        incident_files = list(self.data_dir.glob("incident_*.json"))

        for incident_file in incident_files:
            with open(incident_file, 'r') as f:
                incident_data = json.load(f)

            # Extract features
            sensor_data = np.array(incident_data.get('sensor_data', []))
            event_type = incident_data.get('event_type', 0)
            is_anomaly = incident_data.get('is_anomaly', 0)
            incident_id = incident_data.get('incident_id', 'unknown')

            # Pad or truncate to seq_len
            if len(sensor_data) < self.seq_len:
                padding = np.zeros((self.seq_len - len(sensor_data), self.input_dim))
                sensor_data = np.vstack([sensor_data, padding])
                mask = np.concatenate([
                    np.ones(len(sensor_data)),
                    np.zeros(self.seq_len - len(sensor_data))
                ])
            else:
                sensor_data = sensor_data[:self.seq_len]
                mask = np.ones(self.seq_len)

            incidents.append({
                'sensor_data': torch.FloatTensor(sensor_data),
                'event_type': torch.LongTensor([event_type]),
                'is_anomaly': torch.FloatTensor([is_anomaly]),
                'mask': torch.FloatTensor(mask),
                'incident_id': incident_id
            })

        # Save preprocessed data
        if len(incidents) > 0:
            torch.save(incidents, preprocessed_file)

        return incidents

    def __len__(self) -> int:
        return len(self.incidents)

    def __getitem__(self, idx: int) -> Dict:
        incident = self.incidents[idx]

        if self.transform:
            incident = self.transform(incident)

        return incident


def create_dataloaders(
    data_dir: str,
    batch_size: int = 32,
    val_split: float = 0.2,
    num_workers: int = 4,
    seq_len: int = 512,
    input_dim: int = 64
) -> Tuple[DataLoader, DataLoader]:
    """Create training and validation dataloaders."""

    # Create dataset
    full_dataset = IncidentDataset(data_dir, seq_len=seq_len, input_dim=input_dim)

    # Split into train/val
    val_size = int(len(full_dataset) * val_split)
    train_size = len(full_dataset) - val_size

    train_dataset, val_dataset = random_split(
        full_dataset,
        [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )

    # Create dataloaders
    train_loader = DataLoader(
        train_dataset,
        batch_size=batch_size,
        shuffle=True,
        num_workers=num_workers,
        pin_memory=True,
        drop_last=True
    )

    val_loader = DataLoader(
        val_dataset,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True
    )

    return train_loader, val_loader


class Trainer:
    """Training manager for incident embedding model."""

    def __init__(
        self,
        model: nn.Module,
        train_loader: DataLoader,
        val_loader: DataLoader,
        config: Dict,
        device: str = 'cuda'
    ):
        self.model = model.to(device)
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.config = config
        self.device = device

        # Loss functions
        self.contrastive_loss = ContrastiveLoss(temperature=config.get('temperature', 0.07))
        self.anomaly_loss = AnomalyDetectionLoss()
        self.loss_weights = {
            'contrastive': config.get('contrastive_weight', 1.0),
            'anomaly': config.get('anomaly_weight', 0.5)
        }

        # Optimizer
        self.optimizer = optim.AdamW(
            model.parameters(),
            lr=config.get('lr', 1e-4),
            weight_decay=config.get('weight_decay', 1e-5)
        )

        # Learning rate scheduler
        self.scheduler = optim.lr_scheduler.CosineAnnealingWarmRestarts(
            self.optimizer,
            T_0=config.get('T_0', 10),
            T_mult=config.get('T_mult', 2)
        )

        # TensorBoard
        log_dir = Path(config.get('log_dir', 'logs')) / datetime.now().strftime('%Y%m%d_%H%M%S')
        self.writer = SummaryWriter(log_dir)

        # Checkpointing
        self.checkpoint_dir = Path(config.get('checkpoint_dir', 'checkpoints'))
        self.checkpoint_dir.mkdir(exist_ok=True)

        self.best_val_loss = float('inf')
        self.global_step = 0

    def train_epoch(self, epoch: int) -> Dict[str, float]:
        """Train for one epoch."""
        self.model.train()

        total_loss = 0.0
        total_contrastive_loss = 0.0
        total_anomaly_loss = 0.0

        pbar = tqdm(self.train_loader, desc=f"Epoch {epoch}")

        for batch_idx, batch in enumerate(pbar):
            # Move to device
            sensor_data = batch['sensor_data'].to(self.device)
            event_types = batch['event_type'].squeeze(1).to(self.device)
            is_anomaly = batch['is_anomaly'].squeeze(1).to(self.device)
            mask = batch['mask'].to(self.device)

            # Forward pass
            self.optimizer.zero_grad()

            outputs = self.model(
                sensor_data,
                event_types=event_types,
                mask=mask
            )

            embeddings = outputs['embeddings']
            anomaly_scores = outputs['anomaly_scores']

            # Compute losses
            loss_contrastive = self.contrastive_loss(embeddings, event_types)
            loss_anomaly = self.anomaly_loss(anomaly_scores, is_anomaly)

            loss = (
                self.loss_weights['contrastive'] * loss_contrastive +
                self.loss_weights['anomaly'] * loss_anomaly
            )

            # Backward pass
            loss.backward()

            # Gradient clipping
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)

            self.optimizer.step()

            # Update metrics
            total_loss += loss.item()
            total_contrastive_loss += loss_contrastive.item()
            total_anomaly_loss += loss_anomaly.item()

            # Logging
            if batch_idx % 10 == 0:
                self.writer.add_scalar('train/loss', loss.item(), self.global_step)
                self.writer.add_scalar('train/contrastive_loss', loss_contrastive.item(), self.global_step)
                self.writer.add_scalar('train/anomaly_loss', loss_anomaly.item(), self.global_step)
                self.writer.add_scalar('train/lr', self.optimizer.param_groups[0]['lr'], self.global_step)

            self.global_step += 1

            # Update progress bar
            pbar.set_postfix({
                'loss': f"{loss.item():.4f}",
                'contrast': f"{loss_contrastive.item():.4f}",
                'anomaly': f"{loss_anomaly.item():.4f}"
            })

        num_batches = len(self.train_loader)
        return {
            'loss': total_loss / num_batches,
            'contrastive_loss': total_contrastive_loss / num_batches,
            'anomaly_loss': total_anomaly_loss / num_batches
        }

    @torch.no_grad()
    def validate(self) -> Dict[str, float]:
        """Validate on validation set."""
        self.model.eval()

        total_loss = 0.0
        total_contrastive_loss = 0.0
        total_anomaly_loss = 0.0

        all_embeddings = []
        all_labels = []
        all_anomaly_preds = []
        all_anomaly_labels = []

        for batch in tqdm(self.val_loader, desc="Validation"):
            # Move to device
            sensor_data = batch['sensor_data'].to(self.device)
            event_types = batch['event_type'].squeeze(1).to(self.device)
            is_anomaly = batch['is_anomaly'].squeeze(1).to(self.device)
            mask = batch['mask'].to(self.device)

            # Forward pass
            outputs = self.model(
                sensor_data,
                event_types=event_types,
                mask=mask
            )

            embeddings = outputs['embeddings']
            anomaly_scores = outputs['anomaly_scores']

            # Compute losses
            loss_contrastive = self.contrastive_loss(embeddings, event_types)
            loss_anomaly = self.anomaly_loss(anomaly_scores, is_anomaly)

            loss = (
                self.loss_weights['contrastive'] * loss_contrastive +
                self.loss_weights['anomaly'] * loss_anomaly
            )

            total_loss += loss.item()
            total_contrastive_loss += loss_contrastive.item()
            total_anomaly_loss += loss_anomaly.item()

            # Collect for metrics
            all_embeddings.append(embeddings.cpu())
            all_labels.append(event_types.cpu())
            all_anomaly_preds.append(anomaly_scores.cpu())
            all_anomaly_labels.append(is_anomaly.cpu())

        # Compute metrics
        all_embeddings = torch.cat(all_embeddings)
        all_labels = torch.cat(all_labels)
        all_anomaly_preds = torch.cat(all_anomaly_preds)
        all_anomaly_labels = torch.cat(all_anomaly_labels)

        # Anomaly detection accuracy
        anomaly_acc = ((all_anomaly_preds > 0.5) == all_anomaly_labels).float().mean().item()

        num_batches = len(self.val_loader)
        return {
            'loss': total_loss / num_batches,
            'contrastive_loss': total_contrastive_loss / num_batches,
            'anomaly_loss': total_anomaly_loss / num_batches,
            'anomaly_accuracy': anomaly_acc
        }

    def save_checkpoint(self, epoch: int, is_best: bool = False):
        """Save model checkpoint."""
        checkpoint = {
            'epoch': epoch,
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'scheduler_state_dict': self.scheduler.state_dict(),
            'config': self.config,
            'global_step': self.global_step
        }

        # Save regular checkpoint
        checkpoint_path = self.checkpoint_dir / f"checkpoint_epoch_{epoch}.pt"
        torch.save(checkpoint, checkpoint_path)
        logger.info(f"Saved checkpoint to {checkpoint_path}")

        # Save best model
        if is_best:
            best_path = self.checkpoint_dir / "best_model.pt"
            torch.save(checkpoint, best_path)
            logger.info(f"Saved best model to {best_path}")

    def train(self, num_epochs: int):
        """Full training loop."""
        logger.info(f"Starting training for {num_epochs} epochs")

        for epoch in range(1, num_epochs + 1):
            # Train
            train_metrics = self.train_epoch(epoch)
            logger.info(f"Epoch {epoch} - Train Loss: {train_metrics['loss']:.4f}")

            # Validate
            val_metrics = self.validate()
            logger.info(f"Epoch {epoch} - Val Loss: {val_metrics['loss']:.4f}, "
                       f"Anomaly Acc: {val_metrics['anomaly_accuracy']:.4f}")

            # Log to TensorBoard
            self.writer.add_scalar('val/loss', val_metrics['loss'], epoch)
            self.writer.add_scalar('val/contrastive_loss', val_metrics['contrastive_loss'], epoch)
            self.writer.add_scalar('val/anomaly_loss', val_metrics['anomaly_loss'], epoch)
            self.writer.add_scalar('val/anomaly_accuracy', val_metrics['anomaly_accuracy'], epoch)

            # Learning rate step
            self.scheduler.step()

            # Save checkpoint
            is_best = val_metrics['loss'] < self.best_val_loss
            if is_best:
                self.best_val_loss = val_metrics['loss']

            if epoch % self.config.get('save_every', 5) == 0:
                self.save_checkpoint(epoch, is_best)

        # Final checkpoint
        self.save_checkpoint(num_epochs, is_best=False)

        self.writer.close()
        logger.info("Training complete!")


def main():
    parser = argparse.ArgumentParser(description='Train RoboForensics Incident Embedding Model')

    # Data
    parser.add_argument('--data_dir', type=str, default='python/data/incidents',
                       help='Directory containing incident data')

    # Model
    parser.add_argument('--input_dim', type=int, default=64, help='Input dimension')
    parser.add_argument('--d_model', type=int, default=256, help='Model dimension')
    parser.add_argument('--num_heads', type=int, default=8, help='Number of attention heads')
    parser.add_argument('--num_layers', type=int, default=6, help='Number of transformer layers')
    parser.add_argument('--embedding_dim', type=int, default=128, help='Output embedding dimension')

    # Training
    parser.add_argument('--batch_size', type=int, default=32, help='Batch size')
    parser.add_argument('--num_epochs', type=int, default=100, help='Number of epochs')
    parser.add_argument('--lr', type=float, default=1e-4, help='Learning rate')
    parser.add_argument('--weight_decay', type=float, default=1e-5, help='Weight decay')
    parser.add_argument('--temperature', type=float, default=0.07, help='Contrastive loss temperature')

    # System
    parser.add_argument('--device', type=str, default='cuda' if torch.cuda.is_available() else 'cpu',
                       help='Device to use')
    parser.add_argument('--num_workers', type=int, default=4, help='Number of data loading workers')
    parser.add_argument('--checkpoint_dir', type=str, default='checkpoints', help='Checkpoint directory')
    parser.add_argument('--log_dir', type=str, default='logs', help='TensorBoard log directory')

    args = parser.parse_args()

    # Create config
    config = vars(args)

    logger.info("=" * 80)
    logger.info("RoboForensics Training")
    logger.info("=" * 80)
    logger.info(f"Configuration:")
    for key, value in config.items():
        logger.info(f"  {key}: {value}")
    logger.info("=" * 80)

    # Create data loaders
    train_loader, val_loader = create_dataloaders(
        args.data_dir,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
        input_dim=args.input_dim
    )

    # Create model
    model_config = {
        'input_dim': args.input_dim,
        'd_model': args.d_model,
        'num_heads': args.num_heads,
        'num_layers': args.num_layers,
        'embedding_dim': args.embedding_dim,
        'pooling': 'cls'
    }
    model = create_model(model_config)

    logger.info(f"Model has {sum(p.numel() for p in model.parameters())} parameters")

    # Create trainer
    trainer = Trainer(model, train_loader, val_loader, config, device=args.device)

    # Train
    trainer.train(args.num_epochs)


if __name__ == '__main__':
    main()
