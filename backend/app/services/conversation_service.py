import re
import uuid
import json

from datetime import datetime, timezone
from pathlib import Path

import aiosqlite


def generate_conversation_title(code: str, language: str) -> str:
    """Generate a meaningful conversation title from code."""

    # Try to extract a function name
    function_match = re.search(
        r"(?:def|function|async\s+def|async\s+function)\s+([a-zA-Z_]\w*)",
        code,
    )

    if function_match:
        name = function_match.group(1)
        return name.replace("_", " ").title()

    # Try to extract a class name
    class_match = re.search(
        r"class\s+([a-zA-Z_]\w*)",
        code,
    )

    if class_match:
        name = class_match.group(1)
        return name.replace("_", " ").title()

    # Fallback to the first non-empty line
    first_line = next(
        (line.strip() for line in code.splitlines() if line.strip()),
        "Code Explanation",
    )

    return f"{language.capitalize()} - {first_line[:40]}"


class ConversationService:
    def __init__(self):
        self.db_path = (
            Path(__file__).resolve().parent.parent.parent
            / "data"
            / "conversations.sqlite"
        )

    async def initialize(self):
        """Initialize the conversation database and create tables."""

        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA foreign_keys = ON")

            # Create conversations table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    session_id TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            # Safely migrate conversations table
            cursor = await db.execute("PRAGMA table_info(conversations)")
            columns = await cursor.fetchall()
            column_names = [column[1] for column in columns]

            if "session_id" not in column_names:
                await db.execute("""
                    ALTER TABLE conversations
                    ADD COLUMN session_id TEXT
                """)

            # Create messages table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    code TEXT NOT NULL,
                    language TEXT NOT NULL,
                    explanation TEXT NOT NULL,
                    optimized_code TEXT,
                    optimization_notes TEXT,
                    created_at TEXT NOT NULL,

                    FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
                )
            """)

            # Safely migrate existing messages table
            cursor = await db.execute("PRAGMA table_info(messages)")
            columns = await cursor.fetchall()
            column_names = [column[1] for column in columns]

            if "optimized_code" not in column_names:
                await db.execute("""
                    ALTER TABLE messages
                    ADD COLUMN optimized_code TEXT
                """)

            if "optimization_notes" not in column_names:
                await db.execute("""
                    ALTER TABLE messages
                    ADD COLUMN optimization_notes TEXT
                """)

            await db.commit()

    async def create_conversation(self):
        """Create a new conversation."""

        conversation_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        title = "New Conversation"

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                INSERT INTO conversations (
                    id,
                    title,
                    created_at,
                    updated_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (conversation_id, title, now, now),
            )

            await db.commit()

        return {
            "id": conversation_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
        }

    async def update_session_id(
        self,
        conversation_id: str,
        session_id: str,
    ):
        """Save the LangGraph session ID for a conversation."""

        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE conversations
                SET session_id = ?
                WHERE id = ?
                """,
                (session_id, conversation_id),
            )

            await db.commit()

    async def get_all_conversations(self):
        """Retrieve all conversations, ordered by most recently updated."""

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row

            cursor = await db.execute("""
                SELECT id, title, created_at, updated_at
                FROM conversations
                ORDER BY updated_at DESC
            """)

            rows = await cursor.fetchall()

        return [dict(row) for row in rows]

    async def get_conversation(self, conversation_id: str):
        """Retrieve a conversation along with its messages."""

        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row

            # Fetch conversation details
            cursor = await db.execute(
                """
                SELECT id, title, session_id, created_at, updated_at
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            )

            conversation = await cursor.fetchone()

            if conversation is None:
                return None

            # Fetch conversation messages
            cursor = await db.execute(
                """
                SELECT
                    id,
                    code,
                    language,
                    explanation,
                    optimized_code,
                    optimization_notes,
                    created_at
                FROM messages
                WHERE conversation_id = ?
                ORDER BY created_at ASC
                """,
                (conversation_id,),
            )

            messages = await cursor.fetchall()

        # Normalize message data
        message_list = []

        for message in messages:
            message_data = dict(message)

            # Convert optimization notes JSON into a Python list
            saved_notes = message_data.get("optimization_notes")

            if saved_notes:
                try:
                    message_data["optimization_notes"] = json.loads(saved_notes)
                except (json.JSONDecodeError, TypeError):
                    message_data["optimization_notes"] = []
            else:
                message_data["optimization_notes"] = []

            message_data["optimized_code"] = message_data.get("optimized_code") or ""

            message_list.append(message_data)

        return {
            **dict(conversation),
            "messages": message_list,
        }

    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and all its messages."""

        async with aiosqlite.connect(self.db_path) as db:
            # Check whether the conversation exists
            cursor = await db.execute(
                """
                SELECT id
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            )

            conversation = await cursor.fetchone()

            if conversation is None:
                return False

            # Delete its messages
            await db.execute(
                """
                DELETE FROM messages
                WHERE conversation_id = ?
                """,
                (conversation_id,),
            )

            # Delete the conversation
            await db.execute(
                """
                DELETE FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            )

            await db.commit()

        return True

    async def save_message(
        self,
        conversation_id: str,
        code: str,
        language: str,
        explanation: dict,
        optimized_code: str = "",
        optimization_notes: list[str] | None = None,
    ):
        """Save explanation and optimization results to a conversation."""

        now = datetime.now(timezone.utc).isoformat()

        explanation_json = json.dumps(
            explanation,
            ensure_ascii=False,
        )

        optimization_notes_json = json.dumps(
            optimization_notes or [],
            ensure_ascii=False,
        )

        optimized_code = optimized_code or ""

        # Generate conversation title
        title = generate_conversation_title(code, language)

        async with aiosqlite.connect(self.db_path) as db:
            # Verify conversation exists
            cursor = await db.execute(
                """
                SELECT id
                FROM conversations
                WHERE id = ?
                """,
                (conversation_id,),
            )

            conversation = await cursor.fetchone()

            if conversation is None:
                raise ValueError("Conversation not found")

            # Check whether this is the first message
            cursor = await db.execute(
                """
                SELECT COUNT(*)
                FROM messages
                WHERE conversation_id = ?
                """,
                (conversation_id,),
            )

            message_count = await cursor.fetchone()

            # Save message with explanation and optimization results
            await db.execute(
                """
                INSERT INTO messages (
                    conversation_id,
                    code,
                    language,
                    explanation,
                    optimized_code,
                    optimization_notes,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    conversation_id,
                    code,
                    language,
                    explanation_json,
                    optimized_code,
                    optimization_notes_json,
                    now,
                ),
            )

            # Update conversation title only for first message
            if message_count[0] == 0:
                await db.execute(
                    """
                    UPDATE conversations
                    SET title = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (title, now, conversation_id),
                )
            else:
                await db.execute(
                    """
                    UPDATE conversations
                    SET updated_at = ?
                    WHERE id = ?
                    """,
                    (now, conversation_id),
                )

            await db.commit()

        return {
            "conversation_id": conversation_id,
            "created_at": now,
        }
