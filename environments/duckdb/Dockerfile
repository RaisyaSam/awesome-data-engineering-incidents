FROM public.ecr.aws/docker/library/python:3.12-slim
WORKDIR /lab
RUN useradd -m student && chown student /lab
COPY --chown=student . .
USER student
ENV PATH="/home/student/venv/bin:$PATH"
RUN python -m venv /home/student/venv && pip install --no-cache-dir -e '.[dev]'
