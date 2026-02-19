# FastProxy

A high-performance HTTP/HTTPS proxy server with advanced features including:

- 🔒 **Security**: Built-in WAF with 14+ protection rules
- 🔌 **Plugin System**: Extensible architecture with hot-reload support  
- 📊 **Monitoring**: Real-time metrics and logging
- 🎯 **Caching**: Intelligent HTTP caching with multiple backends
- 🛡️ **SSL/TLS**: Let's Encrypt integration with automatic certificate management
- 🎨 **Web UI**: Modern management interface built with Next.js

## Features

- **Complete Plugin System** with Redis cache backend and request logging plugins
- **Comprehensive WAF Rules** covering OWASP Top 10 and beyond
- **SSL Certificate Management** with Let's Encrypt integration
- **Real-time Monitoring** with audit logs and metrics
- **Modern Web Interface** for configuration and management

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the proxy server
python main.py

# Access web interface
open http://localhost:8081
```

## Documentation

See the `docs/` directory for comprehensive documentation including:
- Plugin System Guide
- WAF Configuration
- SSL Certificate Setup
- API Reference

## License

MIT License - see LICENSE file for details.