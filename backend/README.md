# Image Analysis Application

An AI-powered image analysis application that uses AWS Rekognition to automatically detect and label objects in uploaded images. The application features a React frontend and Flask backend API hosted on AWS EC2, with serverless AWS Lambda processing.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        AWS EC2 Instance                     │
│  ┌─────────────────┐    ┌──────────────────┐               │    ┌─────────────────┐
│  │   React UI      │───▶│   Flask API      │───────────────┼───▶│   AWS S3        │
│  │   (Frontend)    │    │   (Backend)      │               │    │   (Storage)     │
│  │   Port: 3000    │    │   Port: 5000     │               │    └─────────────────┘
│  └─────────────────┘    └──────────────────┘               │             │
└─────────────────────────────────────────────────────────────┘             │
                                │                                           │
                                ▼                                           │
                       ┌──────────────────┐                               │
                       │   DynamoDB       │                               │
                       │   (Results)      │                               │
                       └──────────────────┘                               │
                                ▲                                         │
                                │                                         ▼
                       ┌──────────────────┐              ┌─────────────────┐
                       │   AWS Lambda     │◀─────────────│   S3 Trigger    │
                       │   (Processing)   │              │   (Event)       │
                       └──────────────────┘              └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  AWS Rekognition │
                       │  (AI Analysis)   │
                       └──────────────────┘
```

## ✨ Features

- **Image Upload**: Upload images through a user-friendly React interface
- **AI Analysis**: Automatic object detection and labeling using AWS Rekognition
- **Asynchronous Processing**: Lambda function processes images in the background
- **Real-time Results**: Polling mechanism to fetch analysis results
- **Confidence Scoring**: Each detected label includes confidence percentage
- **Cloud Storage**: Images stored securely in AWS S3

## 🛠️ Tech Stack

**Frontend (EC2):**
- React 19.2.4
- JavaScript/JSX
- CSS for styling
- Nginx (reverse proxy)

**Backend (EC2):**
- Python Flask
- Flask-CORS for cross-origin requests
- Boto3 for AWS service integration
- Gunicorn (WSGI server)

**AWS Services:**
- **S3**: Image storage
- **Lambda**: Serverless image processing
- **Rekognition**: AI-powered image analysis
- **DynamoDB**: Results storage

**Database:**
- AWS DynamoDB (NoSQL)
- Optional: Traditional SQL database (code present but commented)

## 📋 Prerequisites

- **AWS EC2 Instance** (Ubuntu 20.04+ recommended)
- **Python 3.7+** with pip
- **Node.js 14+** with npm
- **AWS Account** with appropriate permissions
- **AWS CLI** configured on EC2 instance
- **Nginx** (for production deployment)
- **PM2** or **systemd** (for process management)
- **Security Group** configured for HTTP/HTTPS traffic

### Required AWS Permissions

Your AWS credentials need access to:
- S3 (read/write)
- Lambda (create/invoke functions)
- DynamoDB (read/write)
- Rekognition (detect labels)

## 🚀 EC2 Deployment & Setup

### 1. EC2 Instance Setup

#### Launch EC2 Instance
- **AMI**: Ubuntu Server 20.04 LTS
- **Instance Type**: t3.small or larger
- **Security Group**: Allow ports 22 (SSH), 80 (HTTP), 443 (HTTPS), 3000 (React dev), 5000 (Flask)

#### Connect to EC2
```bash
ssh -i your-key.pem ubuntu@your-ec2-public-ip
```

#### Update System & Install Dependencies
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip nodejs npm nginx git -y

# Install PM2 for process management
sudo npm install -g pm2
```

### 2. Clone & Setup Project

```bash
git clone <repository-url>
cd image_analysis
```

### 3. Backend Setup on EC2

#### Install Python Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Environment Configuration
Create `.env` file:
```bash
sudo nano .env
```

### 4. Frontend Setup on EC2
```bash
cd image-analyzer-ui
npm install

# Build for production
npm run build
```

### 4. AWS Setup

#### Create S3 Bucket
```bash
aws s3 mb s3://your-bucket-name --region ap-south-1
```

#### Create DynamoDB Table
```bash
aws dynamodb create-table \
  --table-name ImageLabels \
  --attribute-definitions AttributeName=image_id,AttributeType=S \
  --key-schema AttributeName=image_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region ap-south-1
```

#### Deploy Lambda Function
1. Create a deployment package:
```bash
zip -r lambda_function.zip lambda_function.py
```

2. Create the Lambda function:
```bash
aws lambda create-function \
  --function-name image-analyzer \
  --runtime python3.9 \
  --role arn:aws:iam::YOUR_ACCOUNT:role/lambda-execution-role \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://lambda_function.zip \
  --region ap-south-1
```

3. Add S3 trigger to Lambda function via AWS Console or CLI

## 🏃‍♂️ Running on EC2

### 1. Development Mode

#### Start Backend
```bash
source venv/bin/activate
python app.py
```
Backend runs on `http://your-ec2-ip:5000`

#### Start Frontend (Development)
```bash
cd image-analyzer-ui
# Update API endpoint in App.js to use EC2 IP
npm start
```
Frontend runs on `http://your-ec2-ip:3000`

### 2. Production Deployment

#### Backend with PM2
```bash
# Create PM2 ecosystem file
cat > ecosystem.config.js << EOF
module.exports = {
  apps: [{
    name: 'flask-api',
    script: 'app.py',
    interpreter: 'python3',
    cwd: '/home/ubuntu/image_analysis',
    env: {
      FLASK_ENV: 'production'
    }
  }]
}
EOF

# Start with PM2
pm2 start ecosystem.config.js
pm2 save
pm2 startup
```

#### Frontend with Nginx
```bash
# Configure Nginx
sudo nano /etc/nginx/sites-available/image-analyzer
```

Nginx configuration:
```nginx
server {
    listen 80;
    server_name your-domain.com your-ec2-ip;
    
    # Serve React build files
    location / {
        root /home/ubuntu/image_analysis/image-analyzer-ui/build;
        try_files $uri $uri/ /index.html;
    }
    
    # Proxy API requests to Flask
    location /api/ {
        proxy_pass http://localhost:5000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/image-analyzer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## 📁 Project Structure

```
image_analysis/
├── README.md                    # This file
├── requirements.txt            # Python dependencies (create this)
├── .env                        # Environment variables (create this)
├── app.py                      # Flask backend API
├── config.py                   # Configuration loader
├── db.py                       # Database connection utilities
├── lambda_function.py          # AWS Lambda function
├── venv/                       # Python virtual environment
└── image-analyzer-ui/          # React frontend
    ├── package.json
    ├── public/
    │   ├── index.html
    │   ├── manifest.json
    │   └── robots.txt
    └── src/
        ├── App.js              # Main React component
        ├── App.test.js
        ├── index.js            # React entry point
        ├── reportWebVitals.js
        └── setupTests.js
```

## 🔌 API Endpoints

### POST /upload
Upload an image for analysis.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: Form data with `image` field

**Response:**
```json
{
  "image_id": "uuid-filename.jpg",
  "message": "Uploaded. Processing asynchronously."
}
```

### GET /result/{image_id}
Get analysis results for an uploaded image.

**Response (Processing):**
```json
{
  "message": "Processing"
}
```

**Response (Complete):**
```json
{
  "image_id": "uuid-filename.jpg",
  "labels": [
    {
      "name": "Person",
      "confidence": 95.5
    },
    {
      "name": "Car",
      "confidence": 87.2
    }
  ],
  "s3_url": "https://bucket.s3.amazonaws.com/uuid-filename.jpg",
  "timestamp": "1645123456.789"
}
```

## 🔧 Configuration Options

### Environment Variables (.env)
- `AWS_ACCESS_KEY`: Your AWS access key
- `AWS_SECRET_KEY`: Your AWS secret key
- `S3_BUCKET`: Name of your S3 bucket
- `AWS_REGION`: AWS region (default: ap-south-1)
- `FLASK_ENV`: Set to 'production' for production deployment
- `EC2_PUBLIC_IP`: Your EC2 instance public IP

### Rekognition Settings (lambda_function.py)
- `MaxLabels`: Maximum number of labels to return (default: 10)
- `MinConfidence`: Minimum confidence threshold (default: 70%)

##  Troubleshooting

### Common Issues

**1. CORS Errors**
- Ensure Flask-CORS is installed and configured
- Update API endpoints in React app to use EC2 IP address
- Check EC2 security group allows necessary ports

**5. EC2 Connection Issues**
- Verify EC2 security group allows inbound traffic on ports 22, 80, 443, 3000, 5000
- Check that services are running: `pm2 status`, `sudo systemctl status nginx`
- Ensure EC2 instance has sufficient resources

**6. Frontend API Connection**
- Update API base URL in React app from localhost to EC2 public IP
- Example: Change `http://127.0.0.1:5000` to `http://your-ec2-ip:5000`

**2. AWS Permission Errors**
- Verify AWS credentials in `.env` file
- Ensure IAM user has necessary permissions
- Check AWS region configuration

**3. Lambda Not Triggered**
- Verify S3 bucket event notifications are configured
- Check Lambda function permissions
- Review CloudWatch logs for errors

**4. DynamoDB Errors**
- Ensure table exists with correct name (`ImageLabels`)
- Check region configuration matches
- Verify partition key is set as `image_id`

### Debug Mode
Enable debug logging by setting `debug=True` in `app.py` (already enabled).

## 📊 Usage Flow

1. **Upload**: User selects and uploads an image through the React UI
2. **Storage**: Image is uploaded to S3 bucket
3. **Trigger**: S3 upload triggers Lambda function
4. **Analysis**: Lambda calls AWS Rekognition to analyze the image
5. **Storage**: Results are stored in DynamoDB
6. **Retrieval**: Frontend polls the API until results are available
7. **Display**: Labels and confidence scores are displayed to the user
