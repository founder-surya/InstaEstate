# InstaBroker - Property Listing Website

A complete end-to-end property listing website built with Flask, React, and HTML/Tailwind CSS.

## 🏗️ Project Structure

```
instabroker/
├── backend/                 # Flask API Backend
│   ├── app.py              # Main Flask application
│   ├── requirements.txt    # Python dependencies
│   └── properties.db       # SQLite database (auto-created)
├── ui/                     # React Frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API service layer
│   │   └── types/          # TypeScript interfaces
│   ├── package.json
│   └── vite.config.ts
├── html-ui/               # Static HTML Version
│   └── index.html         # Complete HTML/CSS/JS version
└── demo/                  # Original demo reference
```

## 🚀 Features

- **Property Listings**: Browse properties with detailed information
- **Advanced Filtering**: Filter by location, type, price, bedrooms, etc.
- **Agent Information**: View agent details for each property
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Real-time Search**: Filter properties as you type
- **Multiple Frontend Options**: React SPA and static HTML versions

## 🛠️ Technology Stack

### Backend
- **Flask**: Python web framework
- **SQLAlchemy**: Database ORM
- **SQLite**: Database storage
- **Flask-CORS**: Cross-origin resource sharing

### Frontend (React)
- **React 18**: JavaScript library
- **TypeScript**: Type safety
- **Tailwind CSS**: Utility-first CSS
- **Vite**: Build tool
- **Lucide React**: Icon library

### Frontend (HTML)
- **Vanilla JavaScript**: No framework dependencies
- **Tailwind CSS**: Via CDN
- **Font Awesome**: Icon library

## 🏃‍♂️ Running the Application

### Backend Setup

1. **Install Python dependencies:**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **Start the Flask server:**
   ```bash
   python app.py
   ```
   
   The API will be available at `http://localhost:5001`

### React Frontend

1. **Install dependencies:**
   ```bash
   cd ui
   npm install
   ```

2. **Start development server:**
   ```bash
   npm run dev
   ```
   
   The React app will be available at `http://localhost:3000`

### HTML Frontend

Simply open `html-ui/index.html` in a web browser. The HTML version connects directly to the Flask API.

## 📡 API Endpoints

### Properties
- `GET /api/properties` - Get all properties (with optional filters)
- `GET /api/properties/{id}` - Get specific property

### Agents
- `GET /api/agents` - Get all agents
- `GET /api/agents/{id}` - Get specific agent

### Query Parameters for Properties
- `type`: Filter by property type (house, apartment, condo, townhouse)
- `status`: Filter by status (for-sale, for-rent, sold)
- `min_price`: Minimum price filter
- `max_price`: Maximum price filter
- `bedrooms`: Minimum bedrooms
- `bathrooms`: Minimum bathrooms
- `location`: Search in location text

## 🗃️ Database Schema

### Properties Table
- `id`: Primary key
- `title`: Property title
- `price`: Property price
- `location`: Property location
- `bedrooms`: Number of bedrooms
- `bathrooms`: Number of bathrooms
- `area`: Square footage
- `property_type`: Type of property
- `status`: Sale/rent status
- `images`: JSON array of image URLs
- `description`: Property description
- `features`: JSON array of features
- `agent_id`: Foreign key to agent
- `year_built`: Year built
- `parking`: Number of parking spaces

### Agents Table
- `id`: Primary key
- `name`: Agent name
- `email`: Contact email
- `phone`: Contact phone
- `image`: Profile image URL
- `specialization`: Area of specialization
- `experience`: Years of experience

## 🎨 Frontend Features

### React Version
- Component-based architecture
- Type-safe with TypeScript
- Real-time filtering
- Loading states and error handling
- Responsive design with Tailwind CSS

### HTML Version
- Pure JavaScript implementation
- No build process required
- Same functionality as React version
- Lightweight and fast

## 🔧 Development

### Adding New Properties
Properties are seeded automatically when the Flask app starts. To add more properties, modify the `properties_data` array in `backend/app.py`.

### Styling
Both versions use Tailwind CSS for styling. The React version uses Tailwind via npm, while the HTML version uses the CDN.

### Icons
- React version: Lucide React icons
- HTML version: Font Awesome icons

## 🚀 Deployment

### Backend
Deploy the Flask app to platforms like:
- Heroku
- Railway
- DigitalOcean App Platform
- AWS Elastic Beanstalk

### Frontend
Deploy the static builds to:
- Netlify
- Vercel
- GitHub Pages
- AWS S3

## 📝 Sample Data

The application comes with sample data including:
- 6 sample properties (apartments, houses, condos)
- 3 sample agents
- Property images from Pexels
- Realistic property details and pricing

## 🔍 Search & Filter Features

- **Location Search**: Search by city, state, or neighborhood
- **Property Type**: Filter by house, apartment, condo, townhouse
- **Status**: Filter by for-sale, for-rent, or sold
- **Price Range**: Set minimum and maximum price
- **Bedrooms**: Filter by number of bedrooms
- **Real-time Results**: See results update as you type

## 🎯 Future Enhancements

- User authentication and favorites
- Property detail pages
- Contact forms for agents
- Map integration
- Advanced search with more filters
- Property comparison feature
- User reviews and ratings

## 🐳 Docker Deployment

### Prerequisites
- Docker and Docker Compose installed
- Make sure ports 3000, 5001, and 8080 are available
- For Firebase: Firebase project and service account key (optional)

### Quick Start with Docker

1. **SQLite Database (Default)**:
   ```bash
   ./deploy.sh
   ```

2. **Firebase Database**:
   ```bash
   # Setup Firebase first (see Firebase Setup section)
   ./deploy-firebase.sh firebase
   ```

3. **Development Mode**:
   ```bash
   ./deploy.sh development
   ```

### Firebase Setup (Optional)

RSLand supports both SQLite (default) and Firebase Firestore databases:

#### 1. Create Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create project: `rsland-properties`
3. Setup Firestore Database (start in test mode)
4. Enable Authentication > Email/Password

#### 2. Get Service Account Key
1. Project Settings > Service Accounts
2. Generate private key
3. Save as `backend/firebase-service-account.json`

#### 3. Configure Environment
```bash
cp backend/.env.example backend/.env
# Edit backend/.env with your Firebase project ID
```

#### 4. Deploy with Firebase
```bash
./deploy-firebase.sh firebase production
```

### Database Options

| Database | Command | Benefits |
|----------|---------|----------|
| **SQLite** | `./deploy.sh` | Simple, no setup required |
| **Firebase** | `./deploy-firebase.sh firebase` | Cloud-native, scalable, real-time |

### Docker Services

- **Backend API**: `http://localhost:5001`
- **React UI**: `http://localhost:3000`
- **HTML UI**: `http://localhost:8080`

### Testing

```bash
# Test Firebase integration
python3 test-firebase.py

# Test specific endpoints
curl http://localhost:5001/health
curl http://localhost:5001/api/properties
```

### Docker Commands

```bash
# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild a specific service
docker-compose build backend
docker-compose up -d backend

# Scale services
docker-compose up -d --scale backend=2

# Health check
curl http://localhost:5001/health
```

### Docker Architecture

- **Base Container**: `rsland-base` - Common Python dependencies
- **Backend**: Flask API with SQLAlchemy database
- **React UI**: Nginx serving built React app with API proxy
- **HTML UI**: Nginx serving static HTML with API proxy
- **Network**: Isolated Docker network for inter-service communication
- **Volumes**: Persistent database storage

## ☸️ Kubernetes Deployment

### Prerequisites
- Kubernetes cluster (v1.20+)
- kubectl configured to access your cluster
- NGINX Ingress Controller
- cert-manager (optional, for SSL)
- Metrics Server (for auto-scaling)

### Quick Start with Kubernetes

1. **Automated Deployment (GitHub Actions)**:
   - Push to main branch
   - Workflow builds images and deploys automatically
   - Requires `KUBE_CONFIG` secret in GitHub

2. **Manual Deployment**:
   ```bash
   # Deploy to Kubernetes
   ./deploy-k8s.sh
   
   # Cleanup deployment
   ./cleanup-k8s.sh
   ```

### Kubernetes Architecture

- **Namespace**: `instabroker` - Isolated environment
- **Backend**: 3 replicas with HPA (2-10 pods)
- **Frontend**: 2 replicas with HPA (2-8 pods)
- **Services**: ClusterIP for internal communication
- **Ingress**: NGINX for external access with SSL
- **Auto-scaling**: CPU/Memory based scaling
- **Health Checks**: Liveness and readiness probes

### Access URLs

- **Production**: `https://your-domain.com`
- **API**: `https://your-domain.com/api`
- **Health**: `https://your-domain.com/health`

### Monitoring & Scaling

The deployment includes:
- Horizontal Pod Autoscaler (HPA)
- Resource limits and requests
- Health check endpoints
- Rolling updates with zero downtime

See [k8s/README.md](k8s/README.md) for detailed Kubernetes documentation.
