from locust import HttpUser, task, between


class MediPortalUser(HttpUser):
    wait_time = between(1, 3)

    @task(3)
    def browse_doctors(self):
        self.client.get("/doctors")

    @task(2)
    def search_doctors(self):
        self.client.get("/doctors?search=Cardiology")

    @task(1)
    def view_homepage(self):
        self.client.get("/")
