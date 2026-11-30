const API_BASE_URL =
    import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export async function checkBackendHealth() {
    const response = await fetch(`${API_BASE_URL}/health`);

    if (!response.ok) {
        throw new Error(`Backend request failed: ${response.status}`);
    }

    return response.json();
}

export async function explainCode(code, language, sessionId, conversationId) {
    const response = await fetch(`${API_BASE_URL}/api/v1/explain`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            code,
            language,
            session_id: sessionId,
            conversation_id: conversationId,
        }),
    });

    if (!response.ok) {
        throw new Error("Failed to explain code.");
    }

    return response.json();
}

export async function createConversation() {
    const response = await fetch(`${API_BASE_URL}/api/v1/conversations`, {
        method: "POST",
    });

    if (!response.ok) {
        throw new Error("Failed to create conversation.");
    }

    return response.json();
}

export async function getAllConversations() {
    const response = await fetch(`${API_BASE_URL}/api/v1/conversations`);

    if (!response.ok) {
        throw new Error("Failed to fetch conversations.");
    }

    return response.json();
}

export async function getConversation(conversationId) {
    const response = await fetch(
        `${API_BASE_URL}/api/v1/conversations/${conversationId}`,
    );

    if (!response.ok) {
        throw new Error("Failed to fetch conversation.");
    }

    return response.json();
}

export async function deleteConversation(conversationId) {
    const response = await fetch(
        `${API_BASE_URL}/api/v1/conversations/${conversationId}`,
        {
            method: "DELETE",
        },
    );

    if (!response.ok) {
        throw new Error("Failed to delete conversation.");
    }

    return response.json();
}
