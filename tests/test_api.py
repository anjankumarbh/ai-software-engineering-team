import unittest

from unittest.mock import patch

from fastapi.testclient import TestClient

from app.api import app

from app.workflow_service import (
    WorkflowConflictError
)


class TestBackendAPI(unittest.TestCase):

    def setUp(self):

        self.key_patch = patch(
            "app.api_security.BACKEND_API_KEY",
            "test-api-key"
        )

        self.key_patch.start()

        self.addCleanup(
            self.key_patch.stop
        )

        self.client = TestClient(app)

        self.addCleanup(
            self.client.close
        )

        self.headers = {
            "X-API-Key": "test-api-key"
        }

    def test_health(self):

        response = self.client.get(
            "/health",
            headers=self.headers
        )

        self.assertEqual(
            response.status_code, 200
        )

        self.assertEqual(
            response.json()["service_status"],
            "healthy"
        )

    def test_missing_api_key(self):

        response = self.client.get("/health")

        self.assertEqual(
            response.status_code, 401
        )

    def test_invalid_api_key(self):

        response = self.client.get(
            "/health",
            headers={
                "X-API-Key": "wrong-key"
            }
        )

        self.assertEqual(
            response.status_code, 401
        )

    def test_missing_server_configuration(self):

        with patch(
            "app.api_security.BACKEND_API_KEY",
            ""
        ):

            response = self.client.get(
                "/health",
                headers=self.headers
            )

        self.assertEqual(
            response.status_code, 503
        )

    def test_invalid_requirement(self):

        response = self.client.post(
            "/workflows",
            headers=self.headers,
            json={
                "requirement": "hello"
            }
        )

        self.assertEqual(
            response.status_code, 422
        )

    @patch("app.api.start_workflow")
    def test_create_workflow(self, mock_start):

        mock_start.return_value = {
            "thread_id": "test-thread",
            "execution_status": "WAITING_FOR_HUMAN",
            "workflow_status": "SUCCESS",
            "delivery_status": "PENDING",
            "user_request": "Create a Python calculator."
        }

        response = self.client.post(
            "/workflows",
            headers=self.headers,
            json={
                "requirement": "Create a Python calculator."
            }
        )

        self.assertEqual(
            response.status_code, 201
        )

        self.assertEqual(
            response.json()["thread_id"],
            "test-thread"
        )

        mock_start.assert_called_once_with(
            "Create a Python calculator."
        )

    @patch("app.api.resume_workflow")
    def test_resume_workflow(self, mock_resume):

        mock_resume.return_value = {
            "thread_id": "test-thread",
            "execution_status": "COMPLETED",
            "workflow_status": "SUCCESS",
            "delivery_status": "DELIVERED",
            "user_request": "Create a Python calculator.",
            "human_approved": True
        }

        response = self.client.post(
            "/workflows/test-thread/resume",
            headers=self.headers,
            json={
                "response": True
            }
        )

        self.assertEqual(
            response.status_code, 200
        )

        self.assertEqual(
            response.json()["delivery_status"],
            "DELIVERED"
        )

        mock_resume.assert_called_once_with(
            "test-thread", True
        )

    @patch("app.api.recover_workflow")
    def test_recovery_conflict(self, mock_recover):

        mock_recover.side_effect = (
            WorkflowConflictError(
                "No pending execution is available."
            )
        )

        response = self.client.post(
            "/workflows/test-thread/recover",
            headers=self.headers
        )

        self.assertEqual(
            response.status_code, 409
        )

    def test_allowed_cors_origin(self):

        response = self.client.options(
            "/workflows",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": (
                    "content-type,x-api-key"
                )
            }
        )

        self.assertEqual(
            response.status_code, 200
        )

        self.assertEqual(
            response.headers.get(
                "access-control-allow-origin"
            ),
            "http://localhost:5173"
        )

    def test_disallowed_cors_origin(self):

        response = self.client.options(
            "/workflows",
            headers={
                "Origin": "https://unknown.example",
                "Access-Control-Request-Method": "POST"
            }
        )

        self.assertEqual(
            response.status_code, 400
        )


if __name__ == "__main__":

    unittest.main()