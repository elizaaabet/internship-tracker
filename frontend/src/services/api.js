const API_URL = "/api";

async function request(path, method = "GET", data = null) {
  const options = { method };
  if (data !== null) {
    options.headers = { "Content-Type": "application/json" };
    options.body = JSON.stringify(data);
  }
  const response = await fetch(API_URL + path, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    let message = "Ошибка запроса: " + response.status;

    if (typeof error.detail === "string") {
      message = error.detail;
    } else if (Array.isArray(error.detail)) {
      message = error.detail.map(item => item.msg).join("; ");
    }

    throw new Error(message);
  }
  if (response.status === 204) return null;
  return response.json();
}

export const api = {
  getCompanies: () => request("/companies/"),
  createCompany: data => request("/companies/", "POST", data),
  updateCompany: (id, data) => request(`/companies/${id}`, "PUT", data),
  deleteCompany: id => request(`/companies/${id}`, "DELETE"),
  getApplications: () => request("/applications/"),
  createApplication: data => request("/applications/", "POST", data),
  updateApplication: (id, data) => request(`/applications/${id}`, "PUT", data),
  deleteApplication: id => request(`/applications/${id}`, "DELETE"),
  updateStatus: (id, data) => request(`/applications/${id}/status`, "PATCH", data),
  updatePreferences: (id, data) => request(`/applications/${id}/preferences`, "PATCH", data),
  getHistory: id => request(`/applications/${id}/history`),
  getInterviews: () => request("/interviews/"),
  createInterview: data => request("/interviews/", "POST", data),
  updateInterview: (id, data) => request(`/interviews/${id}`, "PUT", data),
  deleteInterview: id => request(`/interviews/${id}`, "DELETE"),
  getStatistics: () => request("/statistics/"),
  getAnalytics: () => request("/analytics/"),
  exportUrl: API_URL + "/exports/applications.csv"
};
