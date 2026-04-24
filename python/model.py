"""
RoboForensics Incident Embedding Model

Real transformer-based architecture for embedding robot incident logs
into a semantic space for similarity search and anomaly detection.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
import math
from typing import Optional, Tuple, Dict


class PositionalEncoding(nn.Module):
    """Sinusoidal positional encoding for transformer."""

    def __init__(self, d_model: int, max_len: int = 5000, dropout: float = 0.1):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)

        position = torch.arange(max_len).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2) * (-math.log(10000.0) / d_model))

        pe = torch.zeros(max_len, 1, d_model)
        pe[:, 0, 0::2] = torch.sin(position * div_term)
        pe[:, 0, 1::2] = torch.cos(position * div_term)

        self.register_buffer('pe', pe)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """
        Args:
            x: Tensor shape [seq_len, batch_size, embedding_dim]
        """
        x = x + self.pe[:x.size(0)]
        return self.dropout(x)


class MultiHeadAttention(nn.Module):
    """Multi-head self-attention mechanism."""

    def __init__(self, d_model: int, num_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % num_heads == 0, "d_model must be divisible by num_heads"

        self.d_model = d_model
        self.num_heads = num_heads
        self.d_k = d_model // num_heads

        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        self.W_o = nn.Linear(d_model, d_model)

        self.dropout = nn.Dropout(dropout)
        self.scale = math.sqrt(self.d_k)

    def forward(self, query: torch.Tensor, key: torch.Tensor, value: torch.Tensor,
                mask: Optional[torch.Tensor] = None) -> Tuple[torch.Tensor, torch.Tensor]:
        batch_size = query.size(0)

        # Linear projections and reshape to (batch, num_heads, seq_len, d_k)
        Q = self.W_q(query).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        K = self.W_k(key).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)
        V = self.W_v(value).view(batch_size, -1, self.num_heads, self.d_k).transpose(1, 2)

        # Scaled dot-product attention
        scores = torch.matmul(Q, K.transpose(-2, -1)) / self.scale

        if mask is not None:
            scores = scores.masked_fill(mask == 0, -1e9)

        attention_weights = F.softmax(scores, dim=-1)
        attention_weights = self.dropout(attention_weights)

        # Apply attention to values
        context = torch.matmul(attention_weights, V)

        # Concatenate heads and apply output projection
        context = context.transpose(1, 2).contiguous().view(batch_size, -1, self.d_model)
        output = self.W_o(context)

        return output, attention_weights


class FeedForward(nn.Module):
    """Position-wise feed-forward network."""

    def __init__(self, d_model: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.linear2(self.dropout(F.gelu(self.linear1(x))))


class TransformerEncoderLayer(nn.Module):
    """Single transformer encoder layer with multi-head attention."""

    def __init__(self, d_model: int, num_heads: int, d_ff: int, dropout: float = 0.1):
        super().__init__()
        self.self_attn = MultiHeadAttention(d_model, num_heads, dropout)
        self.feed_forward = FeedForward(d_model, d_ff, dropout)

        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)

        self.dropout1 = nn.Dropout(dropout)
        self.dropout2 = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor, mask: Optional[torch.Tensor] = None) -> torch.Tensor:
        # Self-attention with residual connection
        attn_output, _ = self.self_attn(x, x, x, mask)
        x = self.norm1(x + self.dropout1(attn_output))

        # Feed-forward with residual connection
        ff_output = self.feed_forward(x)
        x = self.norm2(x + self.dropout2(ff_output))

        return x


class IncidentEmbeddingModel(nn.Module):
    """
    Transformer-based model for encoding robot incident logs into embeddings.

    Architecture:
    - Input: Time series sensor data + categorical event types
    - Transformer encoder with positional encoding
    - Pooling layer (mean/max/cls token)
    - Projection head for contrastive learning

    Args:
        input_dim: Dimension of input features (sensor readings)
        d_model: Transformer hidden dimension
        num_heads: Number of attention heads
        num_layers: Number of transformer encoder layers
        d_ff: Feed-forward dimension
        embedding_dim: Final embedding dimension
        dropout: Dropout probability
        max_seq_len: Maximum sequence length
    """

    def __init__(
        self,
        input_dim: int = 64,
        d_model: int = 256,
        num_heads: int = 8,
        num_layers: int = 6,
        d_ff: int = 1024,
        embedding_dim: int = 128,
        dropout: float = 0.1,
        max_seq_len: int = 512,
        num_event_types: int = 50,
        pooling: str = "mean"
    ):
        super().__init__()

        self.input_dim = input_dim
        self.d_model = d_model
        self.embedding_dim = embedding_dim
        self.pooling = pooling

        # Input projection
        self.input_projection = nn.Linear(input_dim, d_model)

        # Event type embedding (for categorical incident types)
        self.event_embedding = nn.Embedding(num_event_types, d_model)

        # Positional encoding (add 1 for CLS token)
        self.pos_encoder = PositionalEncoding(d_model, max_seq_len + 1, dropout)

        # Transformer encoder layers
        self.encoder_layers = nn.ModuleList([
            TransformerEncoderLayer(d_model, num_heads, d_ff, dropout)
            for _ in range(num_layers)
        ])

        # CLS token for classification-style pooling
        self.cls_token = nn.Parameter(torch.randn(1, 1, d_model))

        # Output projection head
        self.projection_head = nn.Sequential(
            nn.Linear(d_model, d_model // 2),
            nn.LayerNorm(d_model // 2),
            nn.GELU(),
            nn.Dropout(dropout),
            nn.Linear(d_model // 2, embedding_dim)
        )

        # Anomaly detection head (optional)
        self.anomaly_head = nn.Sequential(
            nn.Linear(d_model, d_model // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(d_model // 2, 1),
            nn.Sigmoid()
        )

        self._init_weights()

    def _init_weights(self):
        """Initialize weights using Xavier initialization."""
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)

    def forward(
        self,
        x: torch.Tensor,
        event_types: Optional[torch.Tensor] = None,
        mask: Optional[torch.Tensor] = None,
        return_attention: bool = False
    ) -> Dict[str, torch.Tensor]:
        """
        Forward pass through the model.

        Args:
            x: Input tensor [batch_size, seq_len, input_dim]
            event_types: Event type indices [batch_size, seq_len]
            mask: Attention mask [batch_size, seq_len]
            return_attention: Whether to return attention weights

        Returns:
            Dictionary containing:
                - embeddings: Final embeddings [batch_size, embedding_dim]
                - anomaly_scores: Anomaly scores [batch_size]
                - attention_weights: Optional attention weights
        """
        batch_size, seq_len, _ = x.shape

        # Project input to d_model
        x = self.input_projection(x)

        # Add event type embeddings if provided
        if event_types is not None:
            event_emb = self.event_embedding(event_types)  # [batch_size, d_model]
            event_emb = event_emb.unsqueeze(1)  # [batch_size, 1, d_model]
            x = x + event_emb  # Broadcast to [batch_size, seq_len, d_model]

        # Add CLS token at the beginning
        cls_tokens = self.cls_token.expand(batch_size, -1, -1)
        x = torch.cat([cls_tokens, x], dim=1)

        # Add positional encoding
        x = x.transpose(0, 1)  # [seq_len+1, batch_size, d_model]
        x = self.pos_encoder(x)
        x = x.transpose(0, 1)  # [batch_size, seq_len+1, d_model]

        # Adjust mask for CLS token
        if mask is not None:
            cls_mask = torch.ones(batch_size, 1, device=x.device)
            mask = torch.cat([cls_mask, mask], dim=1)
            mask = mask.unsqueeze(1).unsqueeze(2)  # [batch_size, 1, 1, seq_len+1]

        # Pass through transformer encoder layers
        attention_weights = []
        for layer in self.encoder_layers:
            x = layer(x, mask)

        # Pooling
        if self.pooling == "cls":
            pooled = x[:, 0, :]  # Use CLS token
        elif self.pooling == "mean":
            if mask is not None:
                mask_expanded = mask.squeeze(1).squeeze(1).unsqueeze(-1)
                pooled = (x * mask_expanded).sum(dim=1) / mask_expanded.sum(dim=1)
            else:
                pooled = x.mean(dim=1)
        elif self.pooling == "max":
            pooled = x.max(dim=1)[0]
        else:
            raise ValueError(f"Unknown pooling method: {self.pooling}")

        # Project to embedding space
        embeddings = self.projection_head(pooled)

        # Normalize embeddings for cosine similarity
        embeddings = F.normalize(embeddings, p=2, dim=1)

        # Compute anomaly scores
        anomaly_scores = self.anomaly_head(pooled).squeeze(-1)

        output = {
            "embeddings": embeddings,
            "anomaly_scores": anomaly_scores,
            "pooled_features": pooled
        }

        if return_attention:
            output["attention_weights"] = attention_weights

        return output

    def get_similarity(self, emb1: torch.Tensor, emb2: torch.Tensor) -> torch.Tensor:
        """Compute cosine similarity between embeddings."""
        return F.cosine_similarity(emb1, emb2, dim=-1)


class ContrastiveLoss(nn.Module):
    """
    Supervised contrastive loss for incident embedding learning.

    Similar incidents should have high similarity, dissimilar incidents low similarity.
    """

    def __init__(self, temperature: float = 0.07):
        super().__init__()
        self.temperature = temperature

    def forward(
        self,
        embeddings: torch.Tensor,
        labels: torch.Tensor
    ) -> torch.Tensor:
        """
        Args:
            embeddings: [batch_size, embedding_dim]
            labels: [batch_size] - incident type labels

        Returns:
            Contrastive loss value
        """
        batch_size = embeddings.shape[0]

        # Normalize embeddings
        embeddings = F.normalize(embeddings, p=2, dim=1)

        # Compute similarity matrix
        similarity_matrix = torch.matmul(embeddings, embeddings.T) / self.temperature

        # Create positive/negative masks
        labels = labels.unsqueeze(1)
        mask_positive = (labels == labels.T).float()
        mask_positive.fill_diagonal_(0)  # Exclude self-similarity

        # Compute loss
        exp_sim = torch.exp(similarity_matrix)

        # For each sample, compute log(sum(exp(sim to positives)) / sum(exp(sim to all)))
        log_prob = similarity_matrix - torch.log(exp_sim.sum(dim=1, keepdim=True))

        # Mean of log-likelihood over positive pairs
        mean_log_prob_pos = (mask_positive * log_prob).sum(dim=1) / (mask_positive.sum(dim=1) + 1e-6)

        loss = -mean_log_prob_pos.mean()

        return loss


class AnomalyDetectionLoss(nn.Module):
    """Binary cross-entropy loss for anomaly detection."""

    def __init__(self):
        super().__init__()
        self.bce = nn.BCELoss()

    def forward(self, anomaly_scores: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
        """
        Args:
            anomaly_scores: [batch_size] - predicted anomaly probabilities
            labels: [batch_size] - binary anomaly labels (0=normal, 1=anomaly)

        Returns:
            BCE loss value
        """
        return self.bce(anomaly_scores, labels.float())


def create_model(config: Optional[Dict] = None) -> IncidentEmbeddingModel:
    """
    Factory function to create model with default or custom config.

    Args:
        config: Optional configuration dictionary

    Returns:
        Initialized model
    """
    default_config = {
        "input_dim": 64,
        "d_model": 256,
        "num_heads": 8,
        "num_layers": 6,
        "d_ff": 1024,
        "embedding_dim": 128,
        "dropout": 0.1,
        "max_seq_len": 512,
        "num_event_types": 50,
        "pooling": "cls"
    }

    if config is not None:
        default_config.update(config)

    return IncidentEmbeddingModel(**default_config)
