FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir streamlit==1.55.0 plotly==6.5.2 requests==2.32.5 streamlit-autorefresh==1.0.1
COPY dashboard ./dashboard
EXPOSE 8501
CMD ["streamlit", "run", "dashboard/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
