import axios from 'axios';
import { Version3Client } from 'jira.js';
import { getNextRelease, improveRead, improveWrite } from './lib.mjs';

/**
 * Configuration of the client JIRA
 */
const client = new Version3Client({
    host: process.env.JIRA_HOST, // Without final slash
    authentication: {
        basic: {
            email: process.env.JIRA_EMAIL,
            apiToken: process.env.JIRA_API_TOKEN,
        },
    },
});

/**
 * Function to get the project versions
 * @returns {Object} - Object with the project versions
 */
export async function getProjectVersions() {
    const releases = await client.projectVersions.getProjectVersions({
        projectIdOrKey: 'IMPR'
    });
    const nextRelease = getNextRelease(releases);
    if (!nextRelease) return null;
    return nextRelease;
}
/**
 * Function to get the issues by release
 * @param {Object} release - Object with the release
 * @returns {Object} - Object with the issues
 */
export async function getIssuesByRelease(release) {
    console.log(`Analizando Release: ${release.name} (ID: ${release.id})`);
    const search = await client.issueSearch.searchForIssuesUsingJqlEnhancedSearchPost({
        jql: `project = "IMPR" AND fixVersion = "${release.name}" ORDER BY created DESC`,
        fields: ['id', 'key', 'summary', 'status'],
    });
    return search.issues.map(issue => ({
        id: issue.id,
        key: issue.key
    }));
}

/**
 * Function to get the repository name by issue
 * @param {Object} issue - Object with the issue
 * @returns {Object} - Object with the repository name
 */
export async function getRepositoryNameByIssue(issues) {
    const repositoryNames = [];
    for (const issue of issues) {
        const response = await client.sendRequest({
            method: 'GET',
            url: `${process.env.JIRA_HOST}rest/dev-status/latest/issue/detail?issueId=${issue.id}&applicationType=bitbucket&dataType=branch`
        });
        if (response.errors?.length > 0) {
            console.error('[getRepositoryNameByIssue] error: ', response.errors);
            throw new Error('[getRepositoryNameByIssue] Error al obtener el nombre del repositorio:\n' + JSON.stringify(response.errors));
        }
        if (response.detail?.length > 0) {
            response.detail[0].branches.forEach(branch => {
                repositoryNames.push({
                    branchName: branch.name,
                    repositoryName: branch.repository.name,
                    status: 'unreleased'
                });
            });
        }
    }
    return repositoryNames;
}

/**
 * Function to get the database for the release tracker
 * @param {Object} body - Object with the body
 * @returns {Object} - Object with the response
 */
export async function getTrackerByRelease(body) {
    return await improveRead()
    .select('*')
    .from('release_trackers')
    .where('release_id', body.release_id)
    .andWhere('release_name', body.release_name);
}

/**
 * Function to insert the database for the release tracker
 * @param {Object} body - Object with the body
 * @returns {Object} - Object with the response
 */
export async function insertDatabaseForDb(body) {
    return await improveWrite().insert(body).into('release_trackers');
}

/**
 * Function to update the database for the release tracker
 * @param {Object} body - Object with the body
 * @returns {Object} - Object with the response
 */
export async function updateDatabaseForDb(body) {
    return await improveWrite()
    .update(body)
    .into('release_trackers')
    .where('release_id', body.release_id)
    .andWhere('release_name', body.release_name);
}

/**
 * Function to send the notification
 * @param {Object} message - Object with the message
 * @returns {Object} - Object with the response
 */
export async function sendNotification(message) {
    try {
        console.log('[sendNotification] Enviando notificación a Google Chat...');
        console.log('[sendNotification] Webhook URL:', process.env.GOOGLE_CHAT_WEBHOOK_URL ? process.env.GOOGLE_CHAT_WEBHOOK_URL.substring(0, 50) + '...' : 'UNDEFINED');
        console.log('[sendNotification] Message:', message);
        
        const response = await axios({
            method: 'POST',
            url: process.env.GOOGLE_CHAT_WEBHOOK_URL,
            headers: {
                'Content-Type': 'application/json',
            },
            data: JSON.stringify({
                text: message,
            }),
        });
        
        console.log('[sendNotification] Notificación enviada exitosamente. Status:', response.status);
        return response;
    } catch (error) {
        console.error('[sendNotification] ERROR al enviar notificación a Google Chat:', error.message);
        if (error.response) {
            console.error('[sendNotification] Status:', error.response.status);
            console.error('[sendNotification] Data:', error.response.data);
        }
        throw error;
    }
}