#!/bin/bash

# eSocial Integration System - Complete Test Data Setup
# This script sets up all test data for the application

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

info() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    exit 1
}

print_header() {
    echo -e "${PURPLE}"
    echo "╔══════════════════════════════════════════════════════════════╗"
    echo "║              eSocial Integration System                      ║"
    echo "║                Test Data Setup Script                       ║"
    echo "╚══════════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

check_dependencies() {
    log "Checking dependencies..."
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        error "Python 3 is not installed"
    fi
    
    # Check MongoDB
    if ! nc -z localhost 27017 2>/dev/null; then
        warn "MongoDB is not running on port 27017"
        info "Trying to start MongoDB..."
        
        if systemctl is-active --quiet mongod; then
            log "MongoDB is running via systemd"
        elif systemctl is-active --quiet mongodb; then
            log "MongoDB is running via systemd (mongodb service)"
        elif docker ps | grep -q mongo; then
            log "MongoDB is running via Docker"
        else
            warn "MongoDB may not be running. Attempting to start..."
            sudo systemctl start mongod 2>/dev/null || sudo systemctl start mongodb 2>/dev/null || true
            sleep 3
            
            if ! nc -z localhost 27017 2>/dev/null; then
                error "Could not start MongoDB. Please start MongoDB manually."
            fi
        fi
    fi
    
    log "✓ All dependencies checked"
}

install_python_deps() {
    log "Installing Python dependencies..."
    
    # Check if pymongo is installed
    if ! python3 -c "import pymongo" 2>/dev/null; then
        info "Installing PyMongo..."
        pip3 install pymongo --user || sudo pip3 install pymongo
    fi
    
    log "✓ Python dependencies ready"
}

create_directories() {
    log "Creating necessary directories..."
    
    mkdir -p /app/mock_data
    mkdir -p /app/logs
    mkdir -p /app/backup
    
    log "✓ Directories created"
}

run_database_seeding() {
    log "Running database seeding..."
    
    cd /app
    
    if [[ -f "scripts/seed-database.py" ]]; then
        python3 scripts/seed-database.py
    else
        error "Database seeding script not found"
    fi
}

generate_mock_data() {
    log "Generating CPF mock data..."
    
    cd /app
    
    if [[ -f "scripts/generate-cpf-mock-data.py" ]]; then
        python3 scripts/generate-cpf-mock-data.py
    else
        error "CPF mock data script not found"
    fi
}

verify_data() {
    log "Verifying inserted data..."
    
    # Use mongosh if available, otherwise mongo
    if command -v mongosh &> /dev/null; then
        MONGO_CMD="mongosh"
    elif command -v mongo &> /dev/null; then
        MONGO_CMD="mongo"
    else
        error "No MongoDB client found (mongosh or mongo)"
    fi
    
    # Check data counts
    info "Checking database contents..."
    
    workers_count=$($MONGO_CMD esocial_db --eval "db.workers.countDocuments()" --quiet 2>/dev/null | tail -1)
    events_count=$($MONGO_CMD esocial_db --eval "db.events.countDocuments()" --quiet 2>/dev/null | tail -1)
    batches_count=$($MONGO_CMD esocial_db --eval "db.batches.countDocuments()" --quiet 2>/dev/null | tail -1)
    queries_count=$($MONGO_CMD esocial_db --eval "db.queries.countDocuments()" --quiet 2>/dev/null | tail -1)
    
    echo -e "\n${BLUE}📊 Database Contents:${NC}"
    echo -e "   👥 Workers: ${GREEN}$workers_count${NC}"
    echo -e "   📄 Events: ${GREEN}$events_count${NC}"
    echo -e "   📦 Batches: ${GREEN}$batches_count${NC}"
    echo -e "   🔍 Queries: ${GREEN}$queries_count${NC}"
    
    if [[ "$workers_count" -gt 0 ]] && [[ "$events_count" -gt 0 ]]; then
        log "✓ Data verification successful"
    else
        warn "Data verification shows empty collections"
    fi
}

test_application() {
    log "Testing application endpoints..."
    
    # Check if backend is running
    if curl -s http://localhost:8001/health > /dev/null 2>&1; then
        log "✓ Backend is responding"
        
        # Test workers endpoint
        if curl -s http://localhost:8001/api/workers > /dev/null 2>&1; then
            log "✓ Workers API is working"
        else
            warn "Workers API may not be working"
        fi
        
        # Test events endpoint
        if curl -s http://localhost:8001/api/events > /dev/null 2>&1; then
            log "✓ Events API is working"
        else
            warn "Events API may not be working"
        fi
    else
        warn "Backend is not responding. Start it with:"
        echo "   Ubuntu: sudo supervisorctl start esocial-backend"
        echo "   Docker: docker-compose up -d"
    fi
    
    # Check if frontend is running
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        log "✓ Frontend is responding"
    else
        warn "Frontend is not responding. Start it with:"
        echo "   Ubuntu: sudo supervisorctl start esocial-frontend"
        echo "   Docker: docker-compose up -d"
    fi
}

print_usage_instructions() {
    echo -e "\n${PURPLE}🎯 TESTING INSTRUCTIONS${NC}"
    echo "=========================="
    
    echo -e "\n${BLUE}1. Access the Application:${NC}"
    echo "   Frontend: http://localhost:3000"
    echo "   Backend API: http://localhost:8001"
    echo "   API Docs: http://localhost:8001/docs"
    
    echo -e "\n${BLUE}2. Test Worker Management:${NC}"
    echo "   • Navigate to 'Trabalhadores'"
    echo "   • View the list of 50 dummy workers"
    echo "   • Click on individual workers to see details"
    echo "   • Try editing/creating new workers"
    
    echo -e "\n${BLUE}3. Test Event Generation:${NC}"
    echo "   • Navigate to 'Gerar Eventos'"
    echo "   • Select workers with labor lawsuits"
    echo "   • Generate S-2500 and S-2501 events"
    echo "   • Sign events and create batches"
    
    echo -e "\n${BLUE}4. Test CPF Queries:${NC}"
    echo "   • Navigate to 'Consultar CPF'"
    echo "   • Try these test CPFs:"
    echo ""
    echo "   ✅ Success Cases:"
    echo "     12345678901 - João Silva Santos (Active with lawsuit)"
    echo "     98765432109 - Maria Oliveira Costa (Multiple jobs)"
    echo "     45678912345 - Carlos Eduardo Ferreira (Lawsuit pending)"
    echo "     78912345678 - Ana Paula Rodrigues (No lawsuits)"
    echo "     32165498732 - Roberto Almeida Lima (Terminated with lawsuit)"
    echo ""
    echo "   ❌ Not Found Cases:"
    echo "     11111111111 - CPF not found"
    echo "     22222222222 - No employment records"
    echo "     33333333333 - Not in database"
    echo ""
    echo "   ⚠️  Error Cases:"
    echo "     00000000000 - Invalid CPF"
    echo "     99999999999 - Service unavailable"
    echo "     88888888888 - Timeout error"
    echo "     77777777777 - Invalid credentials"
    
    echo -e "\n${BLUE}5. Test Batch Processing:${NC}"
    echo "   • Navigate to 'Lotes'"
    echo "   • View existing batches"
    echo "   • Create new batches from signed events"
    echo "   • Monitor batch status"
    
    echo -e "\n${BLUE}6. Monitor Status:${NC}"
    echo "   • Navigate to 'Status'"
    echo "   • View system health and statistics"
    echo "   • Check processing status"
}

print_sample_data() {
    echo -e "\n${PURPLE}📋 SAMPLE DATA OVERVIEW${NC}"
    echo "========================"
    
    echo -e "\n${BLUE}Generated Data Includes:${NC}"
    echo "• 50 dummy workers with realistic Brazilian names"
    echo "• Complete address information for all workers"
    echo "• ~33% of workers have labor lawsuits (S-2500 events)"
    echo "• Some workers have tax information (S-2501 events)"
    echo "• Events in various statuses (PENDING, SIGNED, SENT, PROCESSED)"
    echo "• Batches created from signed events"
    echo "• CPF query history with different response types"
    echo "• Realistic CPF numbers with check digits"
    echo "• Employment information and salary data"
    echo "• Legal process numbers following Brazilian format"
    
    echo -e "\n${BLUE}Business Rules Applied:${NC}"
    echo "• Only workers with labor lawsuits can have S-2500 events"
    echo "• Only workers with tax info can have S-2501 events"
    echo "• Events must be signed before batch processing"
    echo "• Batches contain multiple events for efficiency"
    echo "• CPF queries return realistic eSocial-like responses"
    echo "• All dates follow ISO format (YYYY-MM-DD)"
    echo "• Monetary values use Brazilian decimal format"
}

cleanup_on_error() {
    if [[ $? -ne 0 ]]; then
        error "Script failed. Check the error messages above."
        echo -e "\n${YELLOW}Troubleshooting Tips:${NC}"
        echo "1. Make sure MongoDB is running"
        echo "2. Check if you have Python 3 installed"
        echo "3. Verify network connectivity"
        echo "4. Try running with sudo if permission issues occur"
        echo "5. Check system logs for more details"
    fi
}

# Set up error handling
trap cleanup_on_error EXIT

main() {
    print_header
    
    log "Starting eSocial test data setup..."
    
    check_dependencies
    install_python_deps
    create_directories
    
    info "Ready to populate database with test data"
    
    # Ask user confirmation
    echo -e "\n${YELLOW}This will populate the database with dummy data for testing.${NC}"
    read -p "Do you want to continue? (y/N): " -n 1 -r
    echo
    
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        run_database_seeding
        generate_mock_data
        verify_data
        test_application
        
        print_sample_data
        print_usage_instructions
        
        echo -e "\n${GREEN}🎉 Test data setup completed successfully!${NC}"
        echo -e "${GREEN}You can now test the eSocial Integration System with realistic data.${NC}"
        
    else
        info "Test data setup cancelled by user"
    fi
}

# Run main function
main "$@"

# Remove error trap on successful completion
trap - EXIT