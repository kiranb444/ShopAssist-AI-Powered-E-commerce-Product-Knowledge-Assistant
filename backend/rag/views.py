from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from products.serializers import ProductSerializer
from rag.service import NOT_FOUND_MESSAGE, answer_question


class ChatAPIView(APIView):
    """POST /api/chat/ and DELETE /api/chat/."""

    def post(self, request):
        if not isinstance(request.data, dict):
            return Response(
                {"error": "Invalid request payload."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        raw_message = request.data.get("message")
        if raw_message is None:
            return Response(
                {"error": "Please enter a question."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not isinstance(raw_message, str):
            return Response(
                {"error": "Message must be a text string."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        message = raw_message.strip()
        if not message:
            return Response(
                {"error": "Please enter a question."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        explicit_product_id = request.data.get("product_id")
        if explicit_product_id in ("", None):
            explicit_product_id = None

        last_product_id = request.session.get("last_product_id")
        raw_history = request.session.get("chat_history")
        history = raw_history if isinstance(raw_history, list) else []

        result = answer_question(
            message=message,
            explicit_product_id=explicit_product_id,
            last_product_id=last_product_id,
            history=history[-3:],
        )

        if result.get("clear_last_product"):
            request.session.pop("last_product_id", None)
        elif result["new_last_product_id"] is not None:
            request.session["last_product_id"] = result["new_last_product_id"]

        if (
            not result.get("is_error")
            and not result.get("clear_last_product")
            and result["answer"] != NOT_FOUND_MESSAGE
            and result["product"] is not None
        ):
            updated_history = (
                history
                + [
                    {
                        "question": message,
                        "answer": result["answer"],
                        "retrieval_query": result.get("retrieval_query", message),
                    }
                ]
            )[-3:]
            request.session["chat_history"] = updated_history

        product_data = (
            ProductSerializer(result["product"]).data if result["product"] is not None else None
        )

        return Response(
            {
                "answer": result["answer"],
                "product": product_data,
                "sources": result["sources"],
                "used_gemini": result["used_gemini"],
            },
            status=status.HTTP_200_OK,
        )

    def delete(self, request):
        """Clear the session's conversation history and last product."""
        request.session.pop("last_product_id", None)
        request.session.pop("chat_history", None)
        request.session.modified = True
        return Response({"cleared": True}, status=status.HTTP_200_OK)
