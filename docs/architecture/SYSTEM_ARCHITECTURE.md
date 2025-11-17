# System Architecture

## AI Infrastructure Monitoring System - Telangana & Andhra Pradesh

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                            USER INTERFACES                                       │
├──────────────────┬───────────────────┬────────────────┬────────────────────────┤
│  Mobile App      │  Web Dashboard    │  WhatsApp Bot  │  Field Officer App     │
│  (Citizen)       │  (Admin/Officers) │  (Citizen)     │  (Mobile)              │
└────────┬─────────┴─────────┬─────────┴───────┬────────┴──────────┬─────────────┘
         │                   │                 │                   │
         └───────────────────┴─────────────────┴───────────────────┘
                                      │
                              ┌───────▼────────┐
                              │  NGINX         │
                              │  Load Balancer │
                              │  SSL/TLS       │
                              └───────┬────────┘
                                      │
┌─────────────────────────────────────┼─────────────────────────────────────────┐
│                                     │     API GATEWAY LAYER                   │
│                             ┌───────▼────────┐                                │
│                             │   FastAPI      │                                │
│                             │   REST API     │                                │
│                             │   (Port 8000)  │                                │
│                             └───────┬────────┘                                │
└─────────────────────────────────────┼─────────────────────────────────────────┘
                                      │
        ┌─────────────────────────────┼─────────────────────────────┐
        │                             │                             │
┌───────▼──────────┐      ┌──────────▼───────────┐     ┌──────────▼──────────┐
│  Pothole API     │      │  Construction API    │     │  GenAI API          │
│  /api/v1/        │      │  /api/v1/            │     │  /api/v1/genai      │
│  potholes        │      │  constructions       │     │  Chat & RAG         │
└───────┬──────────┘      └──────────┬───────────┘     └──────────┬──────────┘
        │                            │                             │
        └────────────────────────────┼─────────────────────────────┘
                                     │
┌────────────────────────────────────┼────────────────────────────────────────┐
│                          BUSINESS LOGIC LAYER                               │
├─────────────────┬──────────────────┼───────────────┬────────────────────────┤
│  Authentication │  Geolocation     │  Notification │  Report Generation     │
│  & Authorization│  Services        │  Service      │  Service               │
└─────────────────┴──────────────────┴───────────────┴────────────────────────┘
                                     │
        ┌────────────────────────────┼────────────────────────────┐
        │                            │                            │
┌───────▼──────────┐     ┌──────────▼───────────┐    ┌──────────▼──────────┐
│  ML INFERENCE    │     │  VIDEO PROCESSING    │    │  GenAI RAG          │
│  SERVICE         │     │  PIPELINE            │    │  SYSTEM             │
├──────────────────┤     ├──────────────────────┤    ├─────────────────────┤
│                  │     │                      │    │                     │
│ ┌──────────────┐ │     │  ┌──────────────┐   │    │ ┌─────────────────┐ │
│ │ YOLOv8       │ │     │  │ Kafka        │   │    │ │ LangChain       │ │
│ │ Pothole      │ │     │  │ Consumer     │   │    │ │ RAG Pipeline    │ │
│ │ Detector     │ │     │  └──────┬───────┘   │    │ └────────┬────────┘ │
│ └──────┬───────┘ │     │         │           │    │          │          │
│        │         │     │  ┌──────▼───────┐   │    │ ┌────────▼────────┐ │
│ ┌──────▼───────┐ │     │  │ Frame        │   │    │ │ OpenAI GPT-4    │ │
│ │ UNet         │ │     │  │ Extraction   │   │    │ │ LLM             │ │
│ │ Construction │ │     │  └──────┬───────┘   │    │ └────────┬────────┘ │
│ │ Detector     │ │     │         │           │    │          │          │
│ └──────┬───────┘ │     │  ┌──────▼───────┐   │    │ ┌────────▼────────┐ │
│        │         │     │  │ ML Inference │   │    │ │ ChromaDB        │ │
│ ┌──────▼───────┐ │     │  │              │   │    │ │ Vector Store    │ │
│ │ Depth        │ │     │  └──────────────┘   │    │ └─────────────────┘ │
│ │ Estimation   │ │     │                      │    │                     │
│ └──────────────┘ │     └──────────────────────┘    └─────────────────────┘
│                  │                                                         │
│  GPU: NVIDIA T4  │                                                         │
│  or A100         │                                                         │
└──────────────────┘                                                         │
                                     │
┌────────────────────────────────────┼────────────────────────────────────────┐
│                            DATA LAYER                                       │
├─────────────────┬──────────────────┼───────────────┬────────────────────────┤
│                 │                  │               │                        │
│ ┌─────────────┐ │ ┌──────────────┐ │ ┌───────────┐ │ ┌────────────────┐   │
│ │ PostgreSQL  │ │ │ Redis Cache  │ │ │ Kafka     │ │ │ S3/MinIO       │   │
│ │ + PostGIS   │ │ │              │ │ │ Queues    │ │ │ Object Storage │   │
│ ├─────────────┤ │ ├──────────────┤ │ ├───────────┤ │ ├────────────────┤   │
│ │ - Users     │ │ │ - Sessions   │ │ │ - Video   │ │ │ - Images       │   │
│ │ - Potholes  │ │ │ - ML Cache   │ │ │   Streams │ │ │ - Satellite    │   │
│ │ - Construc- │ │ │ - API Cache  │ │ │ - Events  │ │ │   Images       │   │
│ │   tions     │ │ │              │ │ │           │ │ │ - Documents    │   │
│ │ - Reports   │ │ │              │ │ │           │ │ │                │   │
│ └─────────────┘ │ └──────────────┘ │ └───────────┘ │ └────────────────┘   │
└─────────────────┴──────────────────┴───────────────┴────────────────────────┘
                                     │
┌────────────────────────────────────┼────────────────────────────────────────┐
│                     EXTERNAL INTEGRATIONS                                   │
├─────────────────┬──────────────────┼───────────────┬────────────────────────┤
│                 │                  │               │                        │
│ ┌─────────────┐ │ ┌──────────────┐ │ ┌───────────┐ │ ┌────────────────┐   │
│ │ CCTV Feeds  │ │ │ Satellite    │ │ │ WhatsApp  │ │ │ SMS Gateway    │   │
│ │ (GHMC)      │ │ │ Imagery APIs │ │ │ Business  │ │ │ (Notifications)│   │
│ │             │ │ │ - Google     │ │ │ API       │ │ │                │   │
│ │ RTSP Stream │ │ │   Earth      │ │ │           │ │ │                │   │
│ │             │ │ │ - ISRO       │ │ │           │ │ │                │   │
│ │             │ │ │   Bhuvan     │ │ │           │ │ │                │   │
│ └─────────────┘ │ └──────────────┘ │ └───────────┘ │ └────────────────┘   │
└─────────────────┴──────────────────┴───────────────┴────────────────────────┘
                                     │
┌────────────────────────────────────┼────────────────────────────────────────┐
│                      MONITORING & OBSERVABILITY                             │
├─────────────────┬──────────────────┼───────────────┬────────────────────────┤
│                 │                  │               │                        │
│ ┌─────────────┐ │ ┌──────────────┐ │ ┌───────────┐ │ ┌────────────────┐   │
│ │ Prometheus  │ │ │ Grafana      │ │ │ ELK Stack │ │ │ Sentry         │   │
│ │ Metrics     │ │ │ Dashboards   │ │ │ Logging   │ │ │ Error Tracking │   │
│ └─────────────┘ │ └──────────────┘ │ └───────────┘ │ └────────────────┘   │
└─────────────────┴──────────────────┴───────────────┴────────────────────────┘
```

---

## System Components

### 1. Frontend Layer
- **Web Dashboard**: React + TypeScript + Material-UI
- **Mobile App**: React Native (iOS & Android)
- **Field Officer App**: Android native app with offline support
- **WhatsApp Bot**: Integration via WhatsApp Business API

### 2. API Gateway
- **Framework**: FastAPI (Python)
- **Features**:
  - JWT Authentication
  - Rate Limiting
  - Request Validation
  - CORS Handling
  - API Documentation (Swagger/OpenAPI)

### 3. ML Inference Services
- **Pothole Detection**: YOLOv8 object detection
- **Construction Detection**: UNet segmentation
- **Depth Estimation**: Perspective analysis
- **GPU Acceleration**: NVIDIA CUDA

### 4. Data Processing
- **Video Streaming**: Apache Kafka for CCTV feeds
- **Image Processing**: OpenCV, PIL
- **Geospatial**: PostGIS, GeoPandas

### 5. GenAI System
- **RAG Pipeline**: LangChain + ChromaDB
- **LLM**: OpenAI GPT-4
- **Embeddings**: OpenAI text-embedding-ada-002
- **Multi-language**: English, Telugu, Urdu

### 6. Database Layer
- **Primary DB**: PostgreSQL with PostGIS extension
- **Cache**: Redis for session and API caching
- **Vector DB**: ChromaDB for RAG embeddings
- **Object Storage**: S3 or MinIO for media files

### 7. Message Queue
- **Apache Kafka**:
  - Video frame processing
  - Event streaming
  - Async task processing

### 8. Monitoring
- **Metrics**: Prometheus + Grafana
- **Logging**: ELK Stack (Elasticsearch, Logstash, Kibana)
- **Error Tracking**: Sentry
- **Uptime Monitoring**: UptimeRobot

---

## Data Flow

### Pothole Detection Flow
```
1. Image Upload (Mobile/CCTV)
   ↓
2. API Gateway receives image + GPS coordinates
   ↓
3. Image sent to ML Inference Service
   ↓
4. YOLOv8 detects pothole + estimates severity
   ↓
5. Geolocation service resolves address/zone/ward
   ↓
6. Data saved to PostgreSQL
   ↓
7. Notification sent to zone officer
   ↓
8. Dashboard updated in real-time
```

### Illegal Construction Detection Flow
```
1. Satellite image acquired (periodic/on-demand)
   ↓
2. UNet model segments buildings
   ↓
3. Compare with historical imagery (change detection)
   ↓
4. Compare with approved layout maps
   ↓
5. Identify violations (no permit, extra floors, etc.)
   ↓
6. Height estimation using shadow analysis
   ↓
7. Create case in database
   ↓
8. Assign to town planning officer
   ↓
9. Field inspection scheduled
```

### GenAI Chatbot Flow
```
1. User sends message (WhatsApp/Web)
   ↓
2. Intent classification
   ↓
3. Query relevant documents from vector DB
   ↓
4. RAG pipeline generates context
   ↓
5. LLM generates response
   ↓
6. Response translated if needed
   ↓
7. Reply sent to user
```

---

## Deployment Architecture

### Production Environment
```
┌──────────────────────────────────────────┐
│      AWS / Azure / NIC Cloud             │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Kubernetes Cluster (EKS/AKS)      │  │
│  │                                    │  │
│  │  ├── Frontend Pods (3 replicas)   │  │
│  │  ├── Backend Pods (5 replicas)    │  │
│  │  ├── ML Service Pods (2 GPU)      │  │
│  │  ├── GenAI Pods (2 replicas)      │  │
│  │  └── Workers (Celery)             │  │
│  │                                    │  │
│  └────────────────────────────────────┘  │
│                                          │
│  ┌────────────────────────────────────┐  │
│  │  Managed Services                  │  │
│  │                                    │  │
│  │  ├── RDS PostgreSQL (Multi-AZ)    │  │
│  │  ├── ElastiCache Redis             │  │
│  │  ├── S3 Object Storage             │  │
│  │  ├── CloudWatch / Azure Monitor    │  │
│  │  └── Load Balancer (ALB)           │  │
│  │                                    │  │
│  └────────────────────────────────────┘  │
│                                          │
└──────────────────────────────────────────┘
```

### Edge Deployment (GHMC Zones)
```
┌──────────────────────────────────┐
│   Zone Office Edge Server        │
│                                  │
│  ├── CCTV Video Capture         │
│  ├── Local ML Inference         │
│  ├── Offline Capability         │
│  └── Sync to Central Cloud      │
│                                  │
└──────────────────────────────────┘
```

---

## Security Architecture

### Authentication & Authorization
- JWT tokens with refresh mechanism
- Role-based access control (RBAC)
- Multi-factor authentication for admin users
- OAuth 2.0 for third-party integrations

### Data Security
- Encryption at rest (AES-256)
- Encryption in transit (TLS 1.3)
- Database encryption (PostgreSQL native)
- PII data masking

### Network Security
- VPN for zone offices
- Firewall rules (Security Groups)
- DDoS protection (CloudFlare)
- API rate limiting

### Compliance
- Government data policies
- GDPR compliance for citizen data
- Audit logging for all operations
- Regular security audits

---

## Scalability Considerations

### Horizontal Scaling
- **API**: Auto-scaling based on CPU/Memory
- **ML Inference**: GPU pod scaling
- **Database**: Read replicas for queries

### Vertical Scaling
- **GPU Instances**: Scale up for heavy ML workloads
- **Database**: Increase instance size during peak

### Caching Strategy
- **L1**: Application-level caching
- **L2**: Redis for API responses
- **L3**: CDN for static assets

### Load Balancing
- Round-robin for stateless services
- Session affinity for stateful connections
- Geographic routing for multi-region

---

## Disaster Recovery

### Backup Strategy
- **Database**: Daily automated backups, 30-day retention
- **Media Files**: Cross-region replication
- **Configuration**: Version control (Git)

### High Availability
- Multi-AZ deployment
- Active-passive failover
- RPO: 1 hour
- RTO: 4 hours

---

**Architecture Version**: 1.0
**Last Updated**: January 2024
