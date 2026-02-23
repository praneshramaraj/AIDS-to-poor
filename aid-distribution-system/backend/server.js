const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');

// Import routes (we'll implement the controller logic inline or via routers)
const aidController = require('./controllers/aidController');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

// Routes
app.get('/api/health', (req, res) => {
  res.json({ status: 'ok', message: 'Transparent Aid System Backend operates normally.' });
});

// AI endpoints
app.post('/api/ai/predict-needs', aidController.predictNeeds);
app.post('/api/ai/voice-request', aidController.processVoiceRequest);

// Fraud & Tracking endpoints
app.post('/api/fraud/check', aidController.checkFraud);

// Blockchain endpoints
app.post('/api/blockchain/donate', aidController.simulateDonation);
app.get('/api/blockchain/donors', aidController.getDonors);

// Logistics
app.post('/api/logistics/routes', aidController.optimizeRoutes);
app.post('/api/logistics/proof-of-delivery', aidController.submitProofOfDelivery);

// Digital Identity
app.post('/api/identity/verify', aidController.verifySurvivorId);

app.listen(PORT, () => {
  console.log(`Backend server running on port ${PORT}`);
});
