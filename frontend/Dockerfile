# Use an official Node.js runtime as a parent image
FROM node:18-slim AS builder

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app

# Install dependencies
RUN npm install

# Build the frontend
RUN npm run build

# Use nginx to serve the built files
FROM nginx:alpine

COPY --from=builder /app/build /usr/share/nginx/html

# Expose port 80
EXPOSE 80