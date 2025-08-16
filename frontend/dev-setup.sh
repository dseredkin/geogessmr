#!/bin/bash

echo "Setting up ML Service Frontend for development..."

if ! command -v node &> /dev/null; then
    echo "ERROR: Node.js is not installed. Please install Node.js 16+ and try again."
    exit 1
fi

NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 16 ]; then
    echo "ERROR: Node.js version 16+ is required. Current version: $(node --version)"
    exit 1
fi

echo "SUCCESS: Node.js $(node --version) found"

if ! command -v npm &> /dev/null; then
    echo "ERROR: npm is not installed. Please install npm and try again."
    exit 1
fi

echo "SUCCESS: npm $(npm --version) found"

echo "Installing dependencies..."
npm install

if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo "SUCCESS: Dependencies installed successfully"

if [ ! -f ".env.development" ]; then
    echo "Creating development environment file..."
    cat > .env.development << EOF
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_TITLE=ML Service (Development)
EOF
    echo "SUCCESS: Created .env.development"
fi

echo ""
echo "Setup complete! You can now run:"
echo ""
echo "  npm run dev      # Start development server"
echo "  npm run build    # Build for production"
echo "  npm run preview  # Preview production build"
echo ""
echo "Development server will be available at: http://localhost:3000"
echo "Make sure your backend is running at: http://localhost:8000"
echo ""
