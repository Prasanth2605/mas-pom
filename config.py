import os

# Select environment with: set ENV=prod|staging (default: prod)
ENVIRONMENTS = {
    "prod": "https://www.mas.gov.sg",
    "staging": "https://alb-ez-maswb-p-web-cd-186313718.ap-southeast-1.elb.amazonaws.com",
}

BASE_URL = ENVIRONMENTS[os.getenv("ENV", "prod")]
