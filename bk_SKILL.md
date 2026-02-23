---
name: backend-development
description: Guide for creating robust, scalable, and secure backend architectures. Use this skill when users want to build APIs, write server-side code, design database schemas, integrate with blockchains (like Solana), or develop backend systems (Node.js, Express, Python, Go, etc.). Generates production-ready backend code with an emphasis on performance, clean architecture, and security, avoiding generic boilerplate where specific optimizations are needed.
license: Complete terms in LICENSE.txt
---

This skill provides guidance for architecting and implementing production-grade backend systems. It focuses on writing secure, maintainable, and high-performance server-side logic while seamlessly integrating with modern paradigms like AI and blockchain.

When the user provides backend requirements, consider the overarching architecture, data flow, scale, and specific integration points (e.g., blockchain smart contracts, AI inference).

## Architecture & Design Thinking

Before coding, commit to a solid architectural direction:
- **Scalability**: How will this handle high traffic in disaster zones or sudden traffic spikes?
- **Data Integrity**: What data belongs in a traditional DB (PostgreSQL/MongoDB) vs. on-chain (Solana)?
- **Resilience**: How to handle offline capabilities and sync strategies (e.g., mesh offline sync)?
- **Security**: Endpoint protection, rate-limiting, and preventing malicious/fraudulent activities.

**CRITICAL**: Avoid writing monolithic generic code. Separate concerns into logical layers: Routers/Controllers, Services/Business Logic, Data Access/Repositories, and Integrations (Blockchain, AI).

## Backend Development Guidelines

Focus on:
- **Clean API Design**: Use RESTful principles, descriptive endpoints, or GraphQL if appropriate. Ensure standardized JSON responses for success and error conditions.
- **Security & Anti-Fraud**: Implement robust input validation (Zod/Joi), authentication/authorization (JWT, Web3 Wallets), rate-limiting, and intelligent fraud detection logic.
- **Database & State Management**: Model schemas efficiently. Use indexing strategically. When combining Web2 and Web3, maintain reliable mapping between local IDs and on-chain addresses.
- **Error Handling & Observability**: Avoid unhandled exceptions. Implement central error handlers, detailed logging, and transaction rollbacks where needed.
- **Integration Readiness**: Build loosely coupled services for external dependencies. For AI and Blockchain integrations (e.g., Solana), create distinct service modules that handle the complex logic (e.g., Proof of Delivery verification, on-chain minting).

NEVER generate simplistic, unoptimized server boilerplate if the context demands complex distributed logic. Assume the backend needs to handle real-world edge cases like network timeouts, duplicated requests, and large dataset handling.

Execute the vision with precision—deliver a backend that is resilient, performant, and elegantly architected.
