# Setting up YouTube MCP Server with Claude Desktop

## Step 1: Locate the Configuration File

On macOS, the Claude Desktop configuration file is located at:
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

## Step 2: Create or Edit the Configuration File

1. Open Terminal and run:
   ```bash
   mkdir -p ~/Library/Application\ Support/Claude
   ```

2. Open the config file in your editor:
   ```bash
   open -a TextEdit ~/Library/Application\ Support/Claude/claude_desktop_config.json
   ```
   
   Or use your preferred editor (VS Code, nano, vim, etc.)

## Step 3: Add Your MCP Server Configuration

Add the following JSON configuration. **Replace the paths** with your actual paths:

```json
{
  "mcpServers": {
    "youtube-mcp": {
      "command": "~/youtube-mcp/venv/bin/python",
      "args": [
        "~/youtube-mcp/server.py"
      ]
    }
  }
}
```

**Note:** Replace `~/youtube-mcp` with the actual path to your project directory. You can use `$HOME/youtube-mcp` or the full absolute path.

**Important:** 
- Use the **absolute path** to your Python interpreter (from the venv)
- Use the **absolute path** to your `server.py` file
- Make sure the JSON is valid (no trailing commas, proper quotes)

## Step 4: Verify Paths

To get the exact Python path, run:
```bash
cd ~/youtube-mcp  # or wherever you installed the project
source venv/bin/activate
which python
```

This will show you the exact path to use in the config file.

## Step 5: Restart Claude Desktop

After saving the configuration file:
1. Quit Claude Desktop completely (Cmd+Q)
2. Reopen Claude Desktop
3. The YouTube MCP server should now be available

## Step 6: Test It

In Claude Desktop, you can now ask:
- "Get the metadata and transcript for https://www.youtube.com/watch?v=mE7IDf2SmJg"
- "What's the transcript of this YouTube video: [URL]"

## Troubleshooting

### Check Logs
If something doesn't work, check the MCP logs:
```bash
tail -f ~/Library/Logs/Claude/mcp*.log
```

### Common Issues

1. **"Command not found"**: Make sure you're using the absolute path to the Python interpreter
2. **"Module not found"**: Ensure all dependencies are installed in the venv:
   ```bash
   cd ~/youtube-mcp  # or wherever you installed the project
   source venv/bin/activate
   pip install -r requirements.txt
   ```
3. **"Permission denied"**: Make sure the server.py file is executable:
   ```bash
   chmod +x ~/youtube-mcp/server.py
   ```

### Example Complete Config File

If you have multiple MCP servers, your config might look like:

```json
{
  "mcpServers": {
    "youtube-mcp": {
      "command": "~/youtube-mcp/venv/bin/python",
      "args": [
        "~/youtube-mcp/server.py"
      ]
    },
    "other-server": {
      "command": "python",
      "args": ["/path/to/other/server.py"]
    }
  }
}
```

**Note:** Replace `~/youtube-mcp` with your actual project path. You may need to use absolute paths if `~` expansion doesn't work in your config file.

