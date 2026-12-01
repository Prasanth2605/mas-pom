# Local Jenkins controller that can run the MAS-POM Playwright suite.
FROM jenkins/jenkins:lts-jdk17

USER root

# Python for the Jenkinsfile (which calls `python`)
RUN apt-get update \
 && apt-get install -y --no-install-recommends python3 python3-venv python3-pip python-is-python3 unzip libatomic1 \
 && rm -rf /var/lib/apt/lists/*

# Chromium's system libraries, installed as root here so builds running as the
# jenkins user can skip `playwright install --with-deps`.
RUN python3 -m venv /tmp/pw \
 && /tmp/pw/bin/pip install --no-cache-dir playwright \
 && /tmp/pw/bin/playwright install-deps chromium \
 && rm -rf /tmp/pw /var/lib/apt/lists/*

# Allure commandline, used by the Allure Jenkins plugin to render reports
ARG ALLURE_VERSION=2.30.0
RUN curl -fsSL "https://github.com/allure-framework/allure2/releases/download/${ALLURE_VERSION}/allure-${ALLURE_VERSION}.zip" -o /tmp/allure.zip \
 && unzip -q /tmp/allure.zip -d /opt \
 && ln -s "/opt/allure-${ALLURE_VERSION}" /opt/allure \
 && rm /tmp/allure.zip

USER jenkins

COPY plugins.txt /usr/share/jenkins/ref/plugins.txt
RUN jenkins-plugin-cli --plugin-file /usr/share/jenkins/ref/plugins.txt
