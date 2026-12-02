
import os
import re

from locust import HttpUser, task, between


class EdumonitorUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.username = os.getenv("EDUMONITOR_TEST_USERNAME", "")
        self.password = os.getenv("EDUMONITOR_TEST_PASSWORD", "")
        self.authenticated = False

    @task(3)
    def open_signin(self):
        self.client.get("/", name="Sign-in page")

    @task(1)
    def open_index(self):
        self.client.get("/index", name="Index page")

    @task(2)
    def student_login_and_dashboard(self):
        if not self.username or not self.password:
            # Report missing test credentials explicitly.
            with self.client.get(
                "/", name="Login configuration check",
                catch_response=True
            ) as response:
                response.failure(
                    "Set EDUMONITOR_TEST_USERNAME and "
                    "EDUMONITOR_TEST_PASSWORD"
                )
            return

        if not self.authenticated:
            page = self.client.get(
                "/", name="Login form for authentication"
            )

            if page.status_code != 200:
                page.failure("Login page did not load")
                return

            token_match = re.search(
                r'name="csrfmiddlewaretoken"\s+value="([^"]+)"',
                page.text,
            )

            if not token_match:
                with self.client.get(
                    "/", name="CSRF token check",
                    catch_response=True
                ) as response:
                    response.failure(
                        "Could not find the CSRF token in the login page"
                    )
                return

            response = self.client.post(
                "/",
                data={
                    "username": self.username,
                    "password": self.password,
                    "csrfmiddlewaretoken": token_match.group(1),
                },
                headers={"Referer": self.host + "/"},
                name="Student login submission",
                allow_redirects=True,
            )

            if (
                response.status_code == 200
                and "/student/dashboard/" in response.url
            ):
                self.authenticated = True
            else:
                with self.client.get(
                    "/", name="Login outcome check",
                    catch_response=True
                ) as check:
                    check.failure(
                        "Login did not redirect to the student dashboard; "
                        "check test credentials, role, and redirect"
                    )
                return

        with self.client.get(
            "/student/dashboard/",
            name="Student dashboard",
            catch_response=True,
            allow_redirects=True,
        ) as response:
            if response.status_code != 200:
                self.authenticated = False
                response.failure(
                    f"Dashboard returned HTTP {response.status_code}"
                )
            elif "/student/dashboard/" not in response.url:
                self.authenticated = False
                response.failure(
                    "Dashboard request redirected elsewhere"
                )
