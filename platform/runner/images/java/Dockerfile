# Developer Academy 채점 샌드박스: Java 17 + JUnit Platform Console Launcher
# 빌드: docker build -f images/java/Dockerfile -t devacademy-runner-java:17 platform/runner
FROM eclipse-temurin:17-jdk-jammy
COPY lib/junit-platform-console-standalone.jar /opt/runner/lib/junit-platform-console-standalone.jar
COPY images/limited-run /opt/runner/bin/limited-run
RUN chmod 0755 /opt/runner/bin/limited-run \
 && chmod 0644 /opt/runner/lib/junit-platform-console-standalone.jar \
 && groupadd -g 10001 runner \
 && useradd -u 10001 -g 10001 -M -d /work -s /usr/sbin/nologin runner
ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 HOME=/tmp
USER 10001:10001
WORKDIR /work
CMD ["sleep", "300"]
