import { Version3Client } from 'jira.js';

/**
 * Configuration of the client JIRA
 */
export const client = new Version3Client({
    host: process.env.JIRA_HOST, // Without final slash
    authentication: {
        basic: {
            email: process.env.JIRA_EMAIL,
            apiToken: process.env.JIRA_API_TOKEN,
        },
    },
});