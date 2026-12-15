# LANdrop

A local-network file-sharing and real-time clipboard synchronization
application built with Python and FastAPI.

LANdrop enables users to transfer files, text, and images between
devices connected to the same local network without relying on
cloud storage or external services.

## Features

- Cross-device file sharing over Wi-Fi or mobile hotspot.
- Asynchronous, chunk-based file uploads.
- File downloads using FastAPI FileResponse.
- Real-time clipboard synchronization using WebSockets.
- Multiple file uploads with progress tracking.
- Bulk file downloads as ZIP archives.
- Automatic file expiration and cleanup.
- Active-download tracking to reduce cleanup conflicts.
- QR code-based device discovery.
- SQLite-based file metadata persistence.
- Responsive browser-based interface.
- Docker support.

## System Architecture

```text
    Phone / Laptop / Tablet
              |
       Local Wi-Fi Network
              |
        FastAPI Server
              |
    +---------+----------+
    |         |          |
 REST API  WebSocket   Background
    |       Manager      Worker
    |         |          |
    |      Clipboard   TTL Cleanup
    |
    +------------------+
    |                  |
File Storage         SQLite
(File Content)       (Metadata)
```

LANdrop uses a modular monolithic architecture that separates
HTTP request handling, database operations, WebSocket connection
management, and network discovery.

## Technical Stack

| Technology | Purpose |
|------------|---------|
| Python | Core application logic |
| FastAPI | REST API and WebSocket endpoints |
| Uvicorn | ASGI server |
| SQLite | File metadata persistence |
| aiofiles | Asynchronous file operations |
| asyncio | Background task management |
| HTML, CSS, JavaScript | Web interface |
| QRCode | Local network discovery |
| Pytest | Automated testing |
| HTTPX | API testing support |
| Ruff | Linting and formatting |
| uv | Dependency management |
| Docker | Containerization |

## Engineering Highlights

### 1. Chunk-Based File Processing

Files are processed in 64 KB chunks rather than loading the
entire file into application memory.

Asynchronous file operations reduce event-loop blocking during
file writes and improve responsiveness during concurrent requests.

### 2. Real-Time Communication

WebSockets maintain persistent connections between connected
devices and the server.

A connection manager broadcasts clipboard updates to active
clients and removes disconnected clients when communication fails.

### 3. Automatic Resource Cleanup

An asynchronous background worker periodically checks file
expiration timestamps.

Files are configured to expire after 15 minutes. The cleanup
worker checks for expired records every 30 seconds.

Active-download tracking is used to reduce the risk of deleting
files during ongoing individual downloads.

### 4. Database Persistence

SQLite stores file metadata separately from the actual file
content.

Stored metadata includes:

- Unique file identifier
- Original filename
- Storage path
- File size
- Creation timestamp
- Expiration timestamp

Parameterized SQL queries are used for database operations.

### 5. Local Network Discovery

The application detects the local IPv4 address and generates
a QR code in the terminal.

Users can scan the QR code to access the application from
another device connected to the same network.

### 6. Bulk File Downloads

Multiple stored files can be packaged into a temporary ZIP
archive.

ZIP_STORED mode avoids additional compression overhead.
Temporary archives are scheduled for deletion after the response.

### 7. Automated Testing

Unit and integration tests validate API behavior, file
integrity, database operations, and expiration logic.

Tests use temporary directories and isolated databases to avoid
modifying application data.

## Project Structure

```text
LANdrop/
├── src/
│   └── landrop/
│       ├── __init__.py
│       ├── main.py
│       ├── database.py
│       ├── network.py
│       ├── ws_manager.py
│       └── static/
│           └── index.html
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_database.py
├── .dockerignore
├── .gitignore
├── .python-version
├── Dockerfile
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.12 or newer
- uv package manager
- Git
- Devices connected to the same local network

Docker is optional.

### Local Installation

Clone the repository:

```bash
git clone https://github.com/vishvas2001/LANdrop.git
cd LANdrop
```

Install dependencies:

```bash
uv sync
```

Start the application:

```bash
uv run fastapi run src/landrop/main.py --host 0.0.0.0 --port 8000
```

The application prints its local network address and a QR code
in the terminal.

Open the application on the host device:

```text
http://localhost:8000
```

Access it from another device using the generated QR code or
the displayed local network address.

### API Documentation

Interactive OpenAPI documentation is available at:

```text
http://localhost:8000/docs
```

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Web interface |
| GET | `/health` | Application health check |
| POST | `/upload` | Upload a file |
| GET | `/files` | List stored files |
| GET | `/files/{file_id}` | Download a file |
| GET | `/download-all` | Download files as a ZIP archive |
| WS | `/ws` | Real-time clipboard synchronization |

### Health Check

```bash
curl http://localhost:8000/health
```

Example response:

```json
{
    "status": "Active",
    "message": "LANDrop is running."
}
```

### Upload a File

```bash
curl -X POST \
    -F "file=@sample.txt" \
    http://localhost:8000/upload
```

### List Available Files

```bash
curl http://localhost:8000/files
```

### Download a File

```bash
curl -OJ http://localhost:8000/files/<file_id>
```

## Running with Docker

Build the Docker image:

```bash
docker build -t landrop:0.1.0 .
```

Run the container:

```bash
docker run --rm -it -p 8000:8000 landrop:0.1.0
```

For cross-device access using Docker Desktop, configure the
host machine's local network IP:

```bash
docker run --rm -it -p 8000:8000 -e HOST_IP=<YOUR_LAN_IP> landrop:0.1.0
```

Replace `<YOUR_LAN_IP>` with the host machine's local IPv4
address.

On Linux, host networking can also be used:

```bash
docker run --rm -it --network host landrop:0.1.0
```

## Testing

Run the test suite:

```bash
uv run pytest -v
```

The automated test suite covers:

| Category | Coverage |
|----------|----------|
| API | Health checks |
| Upload | File creation and metadata |
| Download | Byte-for-byte file integrity |
| Validation | Invalid file identifiers |
| File listing | Empty and populated storage |
| ZIP archives | Bulk downloads |
| Database | Record insertion and retrieval |
| Expiration | Expired and unexpired records |
| Isolation | Temporary storage and databases |

## Code Quality

Check linting:

```bash
uv run ruff check .
```

Check formatting:

```bash
uv run ruff format --check .
```

## Design Decisions

| Decision | Reason |
|----------|--------|
| Modular monolith | Reduces architectural complexity |
| SQLite | Lightweight local persistence |
| Chunk-based processing | Reduces memory requirements |
| WebSockets | Enables real-time clipboard updates |
| UUID file identifiers | Separates storage paths from original filenames |
| TTL-based cleanup | Controls temporary storage accumulation |
| QR code discovery | Simplifies cross-device access |
| uv | Reproducible dependency management |
| Docker | Consistent application environment |

## Known Limitations

- Designed for trusted local networks.
- Authentication and authorization are not implemented.
- HTTP traffic is not encrypted by default.
- Transfer performance depends on network and hardware conditions.
- File transfers are constrained by available disk space.
- WebSocket state is maintained in application memory.
- Designed primarily for single-process deployment.
- Synchronous SQLite and ZIP operations may block the event loop.
- Concurrent transfers and cleanup mechanisms require further
  stress testing.
- Automated WebSocket and concurrency tests are not yet included.

LANdrop should not be exposed directly to the public internet
without additional security controls.

## Future Improvements

- WebSocket integration testing.
- Concurrent transfer benchmarking.
- Configurable file size and storage limits.
- Password-protected sharing sessions.
- Resumable file transfers.
- Improved error recovery and temporary file cleanup.

## Learning Outcomes

This project demonstrates practical experience with:

- REST API development
- Asynchronous programming
- HTTP and WebSocket communication
- Local computer networking
- File streaming and storage management
- SQL and database persistence
- Background task scheduling
- Resource lifecycle management
- Unit and integration testing
- Containerized application development

## Author

**Vishvas Parmar**

Computer Engineering Graduate | Python Backend & AI Engineering

GitHub: https://github.com/vishvas2001