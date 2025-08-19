# Build base image first: docker build -f Dockerfile.base -t rsland-base .
# Use the base Python image
FROM rsland-base

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directory for Firebase credentials
RUN mkdir -p /app/firebase

# Change ownership to app user
RUN chown -R app:app /app

# Switch to app user
USER app

# Create instance directory for database
RUN mkdir -p instance

# Expose port
EXPOSE 5001

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5001/health || exit 1

# Run the application
CMD ["python", "app.py"]
