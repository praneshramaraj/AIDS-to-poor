// Mock AI Service
exports.predictNeeds = (area) => {
    // Returns mocked AI prediction data for an area based on weather and population
    return {
        area: area || "Zone A",
        riskLevel: "High",
        predictedNeeds: {
            foodKits: 1500,
            waterBottles: 3000,
            medicalKits: 200,
            tents: 50
        },
        confidenceScore: 0.92,
        reasoning: "Heavy rainfall detected in upstream region combined with dense population in flood-prone valley."
    };
};

exports.processVoiceRequest = (transcription) => {
    // Simulates NLP identifying needs from voice input
    const text = (transcription || "").toLowerCase();

    const parsedNeeds = {
        needsMedical: text.includes("doctor") || text.includes("medical") || text.includes("hurt"),
        needsFood: text.includes("food") || text.includes("hungry"),
        needsWater: text.includes("water") || text.includes("thirsty"),
    };

    return {
        status: "processed",
        identifiedNeeds: parsedNeeds,
        urgencyPriority: parsedNeeds.needsMedical ? "High" : "Medium",
        message: "Voice request successfully mapped to relief categories."
    };
};

exports.verifyDeliveryImage = (imageData) => {
    // Mock AI image verification (e.g. detecting a person holding a box)
    if (!imageData) return false;
    // Let's pretend any string length > 20 is a valid base64 image
    if (imageData.length > 20) return true;
    return false;
};
