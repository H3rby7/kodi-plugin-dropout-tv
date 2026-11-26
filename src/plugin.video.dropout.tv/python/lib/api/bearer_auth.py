from requests.auth import AuthBase

class BearerAuth(AuthBase):
  """
  Python Requests Bearer Token Auth Support
  """
  def __init__(self, token: str):
    self.token = token
  def __call__(self, r):
    r.headers["authorization"] = "Bearer " + self.token
    # The session defaults to an HTML 'Accept' header (needed for watch.dropout.tv)
    r.headers["Accept"] = "application/json"
    return r
