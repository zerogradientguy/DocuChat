"""LLM integration using OpenRouter for response generation."""
from typing import List, Tuple
from openai import OpenAI


class LLMService:
    """Handles LLM interactions via OpenRouter for generating chatbot responses."""

    def __init__(
        self,
        api_key: str,
        model: str = "meta-llama/llama-3.2-3b-instruct:free",
        base_url: str = "https://openrouter.ai/api/v1",
        app_name: str = "DocuChat",
        app_url: str = "http://localhost:8000"
    ):
        self.model = model
        self.app_name = app_name
        self.app_url = app_url

        if api_key:
            self.client = OpenAI(
                base_url=base_url,
                api_key=api_key
            )
        else:
            self.client = None

    def generate_response(
        self,
        query: str,
        context: List[Tuple[str, float]],
        conversation_history: List[dict] = None
    ) -> str:
        """
        Generate a response based on query and context.

        Args:
            query: User's question
            context: List of (chunk_text, score) tuples from retrieval
            conversation_history: Optional previous messages

        Returns:
            Generated response string
        """
        if not self.client:
            return self._fallback_response(query, context)

        # Build context string from retrieved chunks
        context_text = "\n\n".join([
            f"[Source {i+1}]: {chunk}"
            for i, (chunk, _) in enumerate(context)
        ])

        # System prompt for RAG
        system_prompt = """You are a helpful assistant that answers questions based on the provided document context.

Rules:
1. Only answer based on the information in the provided context
2. If the context doesn't contain relevant information, say so clearly
3. Be concise and accurate
4. Reference specific parts of the context when relevant
5. If you're unsure, indicate your uncertainty"""

        # Build messages
        messages = [
            {"role": "system", "content": system_prompt}
        ]

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history[-4:])  # Last 4 messages for context

        # Add current query with context
        user_message = f"""Context from documents:
{context_text}

Question: {query}

Please answer based on the context provided above."""

        messages.append({"role": "user", "content": user_message})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=500,
                extra_headers={
                    "HTTP-Referer": self.app_url,
                    "X-Title": self.app_name
                }
            )

            # Check if response has choices
            if not hasattr(response, 'choices') or response.choices is None:
                return "The model returned an invalid response structure. Please try again."

            if len(response.choices) == 0:
                return "The model returned an empty response. Please try again or try a different question."

            choice = response.choices[0]
            if not hasattr(choice, 'message') or choice.message is None:
                return "The model returned a response without a message. Please try again."

            content = choice.message.content
            if not content:
                return "The model returned no content. Please try again."

            return content
        except IndexError as e:
            return f"Error accessing response data: {str(e)}. The model may be unavailable."
        except Exception as e:
            error_msg = str(e)
            # Handle common OpenRouter errors
            if "rate limit" in error_msg.lower():
                return "I'm currently rate limited. Please try again in a moment."
            elif "invalid api key" in error_msg.lower():
                return "API key configuration error. Please check your OpenRouter API key."
            return f"I encountered an error: {error_msg}"

    def _fallback_response(self, query: str, context: List[Tuple[str, float]]) -> str:
        """
        Fallback when no API key is configured.
        Returns relevant context chunks as the response.
        """
        if not context:
            return "No relevant information found in the uploaded documents. Please upload a document first or try a different question."

        response_parts = [
            "Based on the uploaded documents, here are the most relevant excerpts:\n"
        ]

        for i, (chunk, score) in enumerate(context, 1):
            # Truncate long chunks
            display_chunk = chunk[:500] + "..." if len(chunk) > 500 else chunk
            response_parts.append(f"\n**Excerpt {i}** (relevance: {score:.2f}):\n{display_chunk}")

        response_parts.append(
            "\n\n*Note: For AI-generated answers, please configure an OpenRouter API key.*"
        )

        return "\n".join(response_parts)
