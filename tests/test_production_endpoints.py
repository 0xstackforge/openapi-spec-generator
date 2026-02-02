import pytest
import httpx
import json

# Base URL for the API
BASE_URL = "http://localhost:8000"

# Test data
TEST_DOCUMENT = {
    "documents": [
        {
            "id": "test-doc-1",
            "content": "This is a test document.",
            "metadata": {"type": "test", "description": "Test document description", "timestamp": "2023-10-01T00:00:00Z"},
        }
    ]
}


# Test for the chat endpoint
@pytest.mark.asyncio
async def test_chat_endpoint():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        response = await client.post("/chat", json={"messages": [{"role": "user", "content": "Hello, world!"}], "profile": "private_fast"})
        assert response.status_code == 200
        data = response.json()
        assert "response" in data
        assert "status" in data
        assert data["status"] == "success"


# Test for the knowledgebase_add_one endpoint
@pytest.mark.asyncio
async def test_knowledgebase_add_one():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        response = await client.post("/vdb/documents", json=TEST_DOCUMENT)
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "count" in data
        assert data["count"] == 1


# Test for the knowledgebase_get_one endpoint
@pytest.mark.asyncio
async def test_knowledgebase_get_one():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        # First, add a document
        await client.post("/vdb/documents", json=TEST_DOCUMENT)

        # Then, retrieve the document
        response = await client.get(f"/vdb/documents/{TEST_DOCUMENT['documents'][0]['id']}")
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "content" in data
        assert "metadata" in data


# Test for the knowledgebase_query_relevant endpoint
@pytest.mark.asyncio
async def test_knowledgebase_query_relevant():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        # First, add a document
        await client.post("/vdb/documents", json=TEST_DOCUMENT)

        # Then, query the document
        response = await client.get("/vdb/search", params={"query": "test", "limit": 1})
        assert response.status_code == 200
        data = response.json()
        assert "query" in data
        assert "matches" in data
        assert len(data["matches"]) > 0


# Test for the gen_openapi_spec endpoint
@pytest.mark.asyncio
async def test_gen_openapi_spec():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        response = await client.post("/gen/openapi", json={"prompt": "Generate an OpenAPI spec for a simple TODO app.", "profile": "private_fast"})
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)  # Assuming the response is a JSON object


# Test for the gen_ipaas_ui_flow_seq endpoint
@pytest.mark.asyncio
async def test_gen_ipaas_ui_flow_seq():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        response = await client.post("/gen/ipaas", json={"prompt": "Generate a flow for integrating two systems.", "profile": "private_fast"})
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)  # Assuming the response is a JSON object


# Test for the gen_tests_for_postman endpoint
@pytest.mark.asyncio
async def test_gen_tests_for_postman():
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        response = await client.post(
            "/gen/postman-tests",
            json={
                "openapi_spec": json.dumps({"openapi": "3.0.0", "info": {"title": "Sample API", "version": "1.0.0"}, "paths": {}}),
                "profile": "private_fast",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)  # Assuming the response is a JSON object
