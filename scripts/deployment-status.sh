#!/bin/bash

# eSocial Integration System - Deployment Status Script
# This script provides a comprehensive overview of the system status

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Function to print status with icon
print_status() {
    local status=$1
    local message=$2
    
    if [[ "$status" == "ok" ]]; then
        echo -e "✅ ${GREEN}$message${NC}"
    elif [[ "$status" == "warning" ]]; then
        echo -e "⚠️  ${YELLOW}$message${NC}"
    elif [[ "$status" == "error" ]]; then
        echo -e "❌ ${RED}$message${NC}"
    elif [[ "$status" == "info" ]]; then
        echo -e "ℹ️  ${BLUE}$message${NC}"
    else
        echo -e "$message"
    fi
}

# Function to check service status
check_service() {
    local service=$1
    local port=$2
    local url=$3
    
    echo -e "\n${CYAN}=== $service Status ===${NC}"
    
    # Check if port is open
    if nc -z localhost "$port" 2>/dev/null; then
        print_status "ok" "Port $port is open"
        
        # Check HTTP response if URL provided
        if [[ -n "$url" ]]; then
            if curl -s -f "$url" > /dev/null 2>&1; then
                print_status "ok" "HTTP endpoint responding"
                
                # Try to get response time
                response_time=$(curl -s -w "%{time_total}" -o /dev/null "$url" 2>/dev/null || echo "N/A")
                print_status "info" "Response time: ${response_time}s"
            else
                print_status "error" "HTTP endpoint not responding"
            fi
        fi
    else
        print_status "error" "Port $port is not open"
    fi
}

# Function to check MongoDB
check_mongodb() {
    echo -e "\n${CYAN}=== MongoDB Status ===${NC}"
    
    if nc -z localhost 27017 2>/dev/null; then
        print_status "ok" "MongoDB port 27017 is open"
        
        # Try to connect with mongosh first, then mongo
        if command -v mongosh &> /dev/null; then
            if mongosh --eval "db.adminCommand('ping')" --quiet 2>/dev/null; then
                print_status "ok" "MongoDB connection successful (mongosh)"
                
                # Get MongoDB version
                version=$(mongosh --eval "db.version()" --quiet 2>/dev/null | tr -d '"')
                print_status "info" "MongoDB version: $version"
                
                # Check database
                db_status=$(mongosh esocial_db --eval "db.stats().ok" --quiet 2>/dev/null)
                if [[ "$db_status" == "1" ]]; then
                    print_status "ok" "eSocial database accessible"
                    
                    # Count collections
                    workers=$(mongosh esocial_db --eval "db.workers.countDocuments()" --quiet 2>/dev/null || echo "0")
                    events=$(mongosh esocial_db --eval "db.events.countDocuments()" --quiet 2>/dev/null || echo "0")
                    batches=$(mongosh esocial_db --eval "db.batches.countDocuments()" --quiet 2>/dev/null || echo "0")
                    
                    print_status "info" "Workers: $workers, Events: $events, Batches: $batches"
                else
                    print_status "warning" "eSocial database not accessible"
                fi
            else
                print_status "error" "Cannot connect to MongoDB"
            fi
        elif command -v mongo &> /dev/null; then
            if mongo --eval "db.adminCommand('ping')" --quiet 2>/dev/null; then
                print_status "ok" "MongoDB connection successful (mongo)"
                
                version=$(mongo --eval "db.version()" --quiet 2>/dev/null | tr -d '"')
                print_status "info" "MongoDB version: $version"
            else
                print_status "error" "Cannot connect to MongoDB"
            fi
        else
            print_status "warning" "No MongoDB client found (mongosh/mongo)"
        fi
    else
        print_status "error" "MongoDB port 27017 is not open"
    fi
}

# Function to check system resources
check_resources() {
    echo -e "\n${CYAN}=== System Resources ===${NC}"
    
    # CPU usage
    cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
    if (( $(echo "$cpu_usage < 80" | bc -l) )); then
        print_status "ok" "CPU usage: ${cpu_usage}%"
    else
        print_status "warning" "High CPU usage: ${cpu_usage}%"
    fi
    
    # Memory usage
    memory_info=$(free -h | grep "Mem:")
    memory_used=$(echo $memory_info | awk '{print $3}')
    memory_total=$(echo $memory_info | awk '{print $2}')
    print_status "info" "Memory usage: $memory_used / $memory_total"
    
    # Disk usage
    disk_usage=$(df -h / | awk 'NR==2{print $5}' | cut -d'%' -f1)
    if (( disk_usage < 80 )); then
        print_status "ok" "Disk usage: ${disk_usage}%"
    else
        print_status "warning" "High disk usage: ${disk_usage}%"
    fi
}

# Function to check supervisor services
check_supervisor() {
    echo -e "\n${CYAN}=== Supervisor Services ===${NC}"
    
    if command -v supervisorctl &> /dev/null; then
        if sudo supervisorctl status 2>/dev/null | grep -q esocial; then
            sudo supervisorctl status | grep esocial | while read line; do
                service_name=$(echo $line | awk '{print $1}')
                service_status=$(echo $line | awk '{print $2}')
                
                if [[ "$service_status" == "RUNNING" ]]; then
                    print_status "ok" "$service_name: $service_status"
                else
                    print_status "error" "$service_name: $service_status"
                fi
            done
        else
            print_status "warning" "No eSocial services found in supervisor"
        fi
    else
        print_status "info" "Supervisor not available"
    fi
}

# Function to check Docker services
check_docker() {
    echo -e "\n${CYAN}=== Docker Services ===${NC}"
    
    if command -v docker &> /dev/null; then
        if docker info &> /dev/null; then
            print_status "ok" "Docker is running"
            
            # Check for eSocial containers
            if docker ps --format "table {{.Names}}\t{{.Status}}" | grep -q esocial; then
                docker ps --format "table {{.Names}}\t{{.Status}}" | grep esocial | while read line; do
                    container_name=$(echo $line | awk '{print $1}')
                    container_status=$(echo $line | awk '{print $2}')
                    
                    if [[ "$container_status" == "Up"* ]]; then
                        print_status "ok" "$container_name: $container_status"
                    else
                        print_status "error" "$container_name: $container_status"
                    fi
                done
            else
                print_status "info" "No eSocial containers running"
            fi
        else
            print_status "error" "Docker is not running"
        fi
    else
        print_status "info" "Docker not installed"
    fi
}

# Function to check network connectivity
check_network() {
    echo -e "\n${CYAN}=== Network Connectivity ===${NC}"
    
    # Check internal connectivity
    if curl -s --connect-timeout 5 http://localhost:8001/health > /dev/null 2>&1; then
        print_status "ok" "Backend internal connectivity"
    else
        print_status "error" "Backend internal connectivity failed"
    fi
    
    if curl -s --connect-timeout 5 http://localhost:3000 > /dev/null 2>&1; then
        print_status "ok" "Frontend internal connectivity"
    else
        print_status "error" "Frontend internal connectivity failed"
    fi
    
    # Check external connectivity
    if ping -c 1 8.8.8.8 > /dev/null 2>&1; then
        print_status "ok" "External internet connectivity"
    else
        print_status "warning" "External internet connectivity failed"
    fi
}

# Function to check logs for errors
check_logs() {
    echo -e "\n${CYAN}=== Recent Log Analysis ===${NC}"
    
    # Check supervisor logs
    if [[ -f "/var/log/supervisor/esocial-backend.err.log" ]]; then
        error_count=$(tail -100 /var/log/supervisor/esocial-backend.err.log 2>/dev/null | grep -i error | wc -l)
        if [[ $error_count -eq 0 ]]; then
            print_status "ok" "Backend: No recent errors"
        else
            print_status "warning" "Backend: $error_count recent errors"
        fi
    fi
    
    if [[ -f "/var/log/supervisor/esocial-frontend.err.log" ]]; then
        error_count=$(tail -100 /var/log/supervisor/esocial-frontend.err.log 2>/dev/null | grep -i error | wc -l)
        if [[ $error_count -eq 0 ]]; then
            print_status "ok" "Frontend: No recent errors"
        else
            print_status "warning" "Frontend: $error_count recent errors"
        fi
    fi
    
    # Check system logs
    if command -v journalctl &> /dev/null; then
        mongodb_errors=$(journalctl -u mongod --since "1 hour ago" 2>/dev/null | grep -i error | wc -l)
        if [[ $mongodb_errors -eq 0 ]]; then
            print_status "ok" "MongoDB: No recent errors"
        else
            print_status "warning" "MongoDB: $mongodb_errors recent errors"
        fi
    fi
}

# Function to show deployment information
show_deployment_info() {
    echo -e "\n${PURPLE}=== Deployment Information ===${NC}"
    
    print_status "info" "System: $(lsb_release -d 2>/dev/null | cut -f2 || echo 'Unknown')"
    print_status "info" "Kernel: $(uname -r)"
    print_status "info" "Python: $(python3 --version 2>/dev/null || echo 'Not found')"
    print_status "info" "Node.js: $(node --version 2>/dev/null || echo 'Not found')"
    print_status "info" "Docker: $(docker --version 2>/dev/null | cut -d' ' -f3 | tr -d ',' || echo 'Not found')"
    
    if [[ -f "package.json" ]]; then
        version=$(grep '"version"' package.json 2>/dev/null | cut -d'"' -f4 || echo 'Unknown')
        print_status "info" "Application Version: $version"
    fi
    
    print_status "info" "Deployment Time: $(date)"
}

# Main execution
main() {
    clear
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║                eSocial Integration System                    ║"
    echo "║                    Status Dashboard                          ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
    
    show_deployment_info
    check_supervisor
    check_docker
    check_service "Backend API" "8001" "http://localhost:8001/health"
    check_service "Frontend" "3000" "http://localhost:3000"
    check_mongodb
    check_network
    check_resources
    check_logs
    
    echo -e "\n${PURPLE}=== Quick Access Links ===${NC}"
    print_status "info" "Frontend: http://localhost:3000"
    print_status "info" "Backend API: http://localhost:8001"
    print_status "info" "API Documentation: http://localhost:8001/docs"
    
    echo -e "\n${PURPLE}=== Management Commands ===${NC}"
    print_status "info" "Ubuntu - Status: sudo supervisorctl status"
    print_status "info" "Ubuntu - Restart: sudo supervisorctl restart all"
    print_status "info" "Ubuntu - Logs: sudo supervisorctl tail -f esocial-backend"
    print_status "info" "Docker - Status: docker-compose ps"
    print_status "info" "Docker - Restart: docker-compose restart"
    print_status "info" "Docker - Logs: docker-compose logs -f"
    
    echo -e "\n${GREEN}Status check completed at $(date)${NC}"
}

# Run the main function
main "$@"