"""Bedrock-based embedding generation for semantic search."""

import json
import logging
import time
from typing import Any

import boto3
import numpy as np
from botocore.exceptions import ClientError

from ..config import config
from ..models.base import ODCSBaseModel

logger = logging.getLogger(__name__)


class BedrockEmbeddingConfig(ODCSBaseModel):
    """Configuration for Bedrock embedding generation."""

    model_id: str = "amazon.titan-embed-text-v2:0"
    region_name: str = "us-east-1"
    dimensions: int = 1024  # Titan V2 supports 256, 512, or 1024
    normalize: bool = True


class BedrockEmbeddingEngine:
    """Handles embedding generation using AWS Bedrock models."""

    def __init__(
        self,
        config: BedrockEmbeddingConfig | None = None,
        boto_session: boto3.Session | None = None,
    ):
        """Initialize Bedrock embedding engine.

        :param config: Embedding configuration
        :param boto_session: Optional boto3 session for AWS credentials
        """
        self.config = config or BedrockEmbeddingConfig()
        self._session = boto_session
        self._client: Any | None = None
        self._embedding_dim = self.config.dimensions

        logger.info(
            "BedrockEmbeddingEngine initialized with model: %s", self.config.model_id
        )

    @property
    def client(self) -> Any:
        """Lazy load Bedrock runtime client."""
        if self._client is None:
            try:
                if self._session:
                    self._client = self._session.client(
                        "bedrock-runtime", region_name=self.config.region_name
                    )
                else:
                    # Create session with AWS profile from config
                    session = boto3.Session(profile_name=config.aws.profile)
                    self._client = session.client(
                        "bedrock-runtime", region_name=self.config.region_name
                    )
                logger.info(
                    "Bedrock runtime client created successfully "
                    f"(profile: {config.aws.profile})"
                )
            except Exception as exc:
                logger.error("Failed to create Bedrock client: %s", exc)
                raise RuntimeError(f"Failed to create Bedrock client: {exc}") from exc

        return self._client

    @property
    def embedding_dimension(self) -> int:
        """Get embedding dimension."""
        return self._embedding_dim

    def embed_text(self, text: str) -> list[float]:
        """Generate embedding for text using Bedrock.

        :param text: Text to embed
        :returns: Vector embedding as list of floats
        :raises ValueError: If text is empty
        :raises RuntimeError: If embedding generation fails
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        try:
            start_time = time.time()

            # Prepare request body for Titan Embeddings V2
            request_body = {
                "inputText": text.strip(),
                "dimensions": self.config.dimensions,
                "normalize": self.config.normalize,
            }

            # Call Bedrock
            response = self.client.invoke_model(
                modelId=self.config.model_id,
                body=json.dumps(request_body),
                contentType="application/json",
                accept="application/json",
            )

            # Parse response
            response_body = json.loads(response["body"].read())
            embedding = response_body.get("embedding", [])

            if not embedding:
                raise RuntimeError("No embedding returned from Bedrock")

            elapsed_time = time.time() - start_time
            logger.debug("Generated embedding in %.3fs", elapsed_time)

            return embedding

        except ClientError as exc:
            error_code = exc.response.get("Error", {}).get("Code", "Unknown")
            error_msg = exc.response.get("Error", {}).get("Message", str(exc))
            logger.error("Bedrock API error (%s): %s", error_code, error_msg)
            raise RuntimeError(f"Bedrock embedding failed: {error_msg}") from exc
        except Exception as exc:
            logger.error("Failed to generate embedding: %s", exc)
            raise RuntimeError(f"Embedding generation failed: {exc}") from exc

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts.

        :param texts: List of texts to embed
        :returns: List of vector embeddings
        :raises ValueError: If texts list is empty
        """
        if not texts:
            raise ValueError("Texts list cannot be empty")

        embeddings = []
        for text in texts:
            try:
                embedding = self.embed_text(text)
                embeddings.append(embedding)
            except Exception as exc:
                logger.warning("Failed to embed text, using zero vector: %s", exc)
                # Use zero vector as fallback
                embeddings.append([0.0] * self.embedding_dimension)

        return embeddings

    def calculate_similarity(
        self, embedding1: list[float], embedding2: list[float]
    ) -> float:
        """Calculate cosine similarity between two embeddings.

        :param embedding1: First embedding vector
        :param embedding2: Second embedding vector
        :returns: Cosine similarity score (0.0 to 1.0)
        :raises ValueError: If embeddings have different dimensions
        """
        if len(embedding1) != len(embedding2):
            raise ValueError("Embeddings must have the same dimension")

        if not embedding1 or not embedding2:
            return 0.0

        try:
            # Convert to numpy arrays
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)

            # Calculate cosine similarity
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            similarity = dot_product / (norm1 * norm2)

            # Ensure result is in [0, 1] range
            similarity = max(0.0, min(1.0, (similarity + 1.0) / 2.0))

            return float(similarity)

        except Exception as exc:
            logger.warning("Failed to calculate similarity: %s", exc)
            return 0.0

    def get_statistics(self) -> dict[str, Any]:
        """Get embedding engine statistics.

        :returns: Dictionary with engine statistics
        """
        return {
            "model_id": self.config.model_id,
            "region": self.config.region_name,
            "embedding_dimension": self.embedding_dimension,
            "normalize": self.config.normalize,
            "client_initialized": self._client is not None,
        }
