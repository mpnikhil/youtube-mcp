#!/bin/bash
# Helper script to set up Claude Desktop configuration
# Run this script from the youtube-mcp project directory

CONFIG_DIR="$HOME/Library/Application Support/Claude"
CONFIG_FILE="$CONFIG_DIR/claude_desktop_config.json"

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVER_DIR="$SCRIPT_DIR"
PYTHON_PATH="$SERVER_DIR/venv/bin/python"
SERVER_PATH="$SERVER_DIR/server.py"

echo "Setting up Claude Desktop configuration..."
echo ""
echo "Using project directory: $SERVER_DIR"
echo ""

# Verify paths exist
if [ ! -f "$SERVER_PATH" ]; then
    echo "❌ Error: server.py not found at $SERVER_PATH"
    echo "   Make sure you're running this script from the youtube-mcp directory"
    exit 1
fi

if [ ! -f "$PYTHON_PATH" ]; then
    echo "❌ Error: Python not found at $PYTHON_PATH"
    echo "   Make sure you've created a virtual environment: python3 -m venv venv"
    exit 1
fi

echo ""

# Create config directory if it doesn't exist
mkdir -p "$CONFIG_DIR"

# Check if config file exists
if [ -f "$CONFIG_FILE" ]; then
    echo "Found existing config file: $CONFIG_FILE"
    echo "Backing up to: ${CONFIG_FILE}.backup"
    cp "$CONFIG_FILE" "${CONFIG_FILE}.backup"
else
    echo "Creating new config file: $CONFIG_FILE"
fi

# Create the configuration JSON
cat > "$CONFIG_FILE" << EOF
{
  "mcpServers": {
    "youtube-mcp": {
      "command": "$PYTHON_PATH",
      "args": [
        "$SERVER_PATH"
      ]
    }
  }
}
EOF

echo ""
echo "✅ Configuration file created/updated!"
echo ""
echo "Configuration saved to: $CONFIG_FILE"
echo ""
echo "Next steps:"
echo "1. Restart Claude Desktop (quit completely with Cmd+Q)"
echo "2. Reopen Claude Desktop"
echo "3. The YouTube MCP server should now be available!"
echo ""
echo "To test, ask Claude:"
echo "  'Get the metadata and transcript for https://www.youtube.com/watch?v=mE7IDf2SmJg'"
echo ""

