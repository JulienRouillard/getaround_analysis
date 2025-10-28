FROM continuumio/miniconda3

RUN apt-get update -y && apt-get install -y \
    nano \
    unzip \
    curl

RUN useradd -m -u 1000 user

USER user

ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH

WORKDIR $HOME/app

COPY --chown=user requirements-api.txt /home/user/app/requirements-api.txt
RUN pip install --no-cache-dir -r requirements-api.txt

COPY --chown=user . $HOME/app

CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-7860}
