// Mock Blockchain Service for Solana integration
let mockDonations = [
    { donorName: 'Alice P.', amount: 500, txHash: '5xYj...9aP1', timestamp: Date.now() - 86400000 },
    { donorName: 'GlobalReliefOrg', amount: 10000, txHash: '7HqQ...LmKx', timestamp: Date.now() - 4000000 }
];

let mockDeliveries = [];

exports.recordDonation = (donorName, amount) => {
    const txHash = Math.random().toString(36).substring(2, 15) + Math.random().toString(36).substring(2, 15);
    const newDonation = {
        donorName: donorName || "Anonymous",
        amount: amount,
        txHash: txHash.substring(0, 10) + '...',
        timestamp: Date.now()
    };
    mockDonations.push(newDonation);
    return { status: 'success', txDetails: newDonation };
};

exports.getRecentDonors = () => {
    return mockDonations.sort((a, b) => b.timestamp - a.timestamp);
};

exports.recordDelivery = (deliveryId, survivorId, aidType) => {
    const blockHash = "block_" + Math.random().toString(36).substring(2, 8);
    mockDeliveries.push({
        deliveryId,
        survivorId,
        aidType,
        blockHash,
        timestamp: Date.now()
    });
    return blockHash;
};
