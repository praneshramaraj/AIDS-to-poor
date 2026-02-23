const aiService = require('../services/aiService');
const blockchainService = require('../services/blockchainService');

exports.predictNeeds = (req, res) => {
    const { area } = req.body;
    const prediction = aiService.predictNeeds(area);
    res.json(prediction);
};

exports.processVoiceRequest = (req, res) => {
    // In a real scenario, req.body would contain audio data or text transcribed from audio
    const { voiceTranscription } = req.body;
    const result = aiService.processVoiceRequest(voiceTranscription);
    res.json(result);
};

exports.checkFraud = (req, res) => {
    const { survivorId, areaId } = req.body;
    // Mock fraud check: if user ID ends with '99', flag as suspicious
    const isSuspicious = survivorId && survivorId.endsWith('99');

    if (isSuspicious) {
        return res.status(403).json({
            status: 'fraud_detected',
            message: 'Suspicious activity: Multiple aid requests in short time window.',
            action: 'Requires human verification'
        });
    }

    res.json({ status: 'clear', message: 'Identity verified. No fraud detected.' });
};

exports.simulateDonation = (req, res) => {
    const { donorName, amount } = req.body;
    const tx = blockchainService.recordDonation(donorName, amount);
    res.json(tx);
};

exports.getDonors = (req, res) => {
    const donors = blockchainService.getRecentDonors();
    res.json(donors);
};

exports.optimizeRoutes = (req, res) => {
    const { startLocation, destinations } = req.body;
    // Mock optimization logic
    res.json({
        optimizedRoute: destinations,
        estimatedTimeMinutes: destinations.length * 15, // 15 mins per stop
        message: "Routes optimized for fastest delivery to highest priority needs."
    });
};

exports.submitProofOfDelivery = (req, res) => {
    const { deliveryId, volunteerId, survivorId, imageData } = req.body;

    // AI verifies the image
    const isVerified = aiService.verifyDeliveryImage(imageData);

    if (isVerified) {
        // Record on blockchain
        blockchainService.recordDelivery(deliveryId, survivorId, 'Aid Kit X');
        res.json({ status: 'success', message: 'Delivery verified by AI and recorded on chain.' });
    } else {
        res.status(400).json({ status: 'failed', message: 'AI verification failed. Please upload a clear image of the recipient.' });
    }
};

exports.verifySurvivorId = (req, res) => {
    const { qrCodeData } = req.body;
    // Mock verification of digital ID wallet
    res.json({
        status: 'verified',
        survivorName: 'John Doe',
        familySize: 4,
        aidStatus: 'eligible'
    });
};
