import { formatNotificationMessage } from './lib.mjs';
import {
    getProjectVersions,
    getIssuesByRelease,
    getRepositoryNameByIssue,
    getTrackerByRelease,
    sendNotification,
    insertDatabaseForDb,
    updateDatabaseForDb
} from './model.mjs';
import { runFargateTask } from './lib.mjs';

const bambooBranches = [
    "support_automation"
];


/**
 * Stacks to monitor
 */
const stacks = [
    {
        stack: "improve-automation",
        repository: "project-tools-santillana/improve"
    },
    {
        stack: "api-improve-qa",
        repository: "project-tools-santillana/api_improve"
    },
    {
        stack: "backoffice-qa",
        repository: "project-tools-santillana/improve-backoffice"
    },
    {
        stack: "platform-qa",
        repository: "project-tools-santillana/improve"
    },
    {
        stack: "visor-qa",
        repository: "project-tools-santillana/visor_evaluaciones"
    }
];

/**
 * Handler to monitor the stacks
 * @param {Object} event - Event from CloudFormation
 * @returns {Object} - Response from the handler
 */
export const handler = async (event) => {
    if (true) {
        try {
            const date = new Date().toISOString();
            console.log("Running automation manually");
            await runFargateTask({
                AWS_ACCESS_KEY_ID: process.env.ACCESS_KEY_ID,
                AWS_SECRET_ACCESS_KEY: process.env.SECRET_ACCESS_KEY,
                AWS_DEFAULT_REGION: process.env.S3_REGION,
                RELEASE_NAME: `${date} - Automation Error`,
                S3_BUCKET_NAME: process.env.S3_BUCKET_NAME,
                DOCKER_IMAGE: process.env.DOCKER_IMAGE,
                GOOGLE_CHAT_WEBHOOK_URL: process.env.GOOGLE_CHAT_WEBHOOK_URL,
            });
            console.log("Automation executed successfully");
            return {
                statusCode: 200,
                body: {
                    message: `Automation executed successfully`
                }
            };
        } catch (error) {
            console.error("Error:", error);
            await sendNotification(`Error: ${error}`);
            return {
                statusCode: 500,
                body: {
                    message: `Error: ${error}`
                }
            };
        }
    }
    const stack = stacks?.find(object => object?.stack === event?.stack);
    if (event?.source === "aws.cloudwatch") {
        const payload = Buffer.from(event.awslogs.data, 'base64');
        const logData = JSON.parse(zlib.gunzipSync(payload).toString('utf8'));
        console.log("Log recibido:", JSON.stringify(logData, null, 2));
        return;
    } else if (stack) {
        const bambooBranch = bambooBranches?.find(object => object === event?.branch);
        if (!bambooBranch) {
            return {
                statusCode: 200,
                body: {
                    message: `Rama ejecutada: ${event?.branch}`
                }
            };
        }
        try {
            const nextRelease = await getProjectVersions();
            if (!nextRelease) {
                const message = `Error: No se encontró el siguiente release para la stack: ${stack?.stack}`;
                console.error(message);
                await sendNotification(message);
                return {
                    statusCode: 200,
                    body: {
                        message: `Error: No se encontró el siguiente release para la stack: ${stack?.stack}`
                    }
                };
            }
            const issues = await getIssuesByRelease(nextRelease);
            const repositoryNames = await getRepositoryNameByIssue(issues);
            const notificationMessage = formatNotificationMessage(stack?.stack, nextRelease, issues, repositoryNames);
            await sendNotification(notificationMessage);
            const body = {
                release_id: parseInt(nextRelease.id),
                release_name: nextRelease.name,
                issue_keys: JSON.stringify(issues.map(issue => issue.key)),
                related_repositories: [],
            }
            repositoryNames.forEach(repository => {
                const findRepository = stack?.repository === repository?.repositoryName;
                if (findRepository) {
                    body.related_repositories.push({
                        ...repository,
                        status: 'released'
                    });
                } else {
                    body.related_repositories.push(repository);
                }
            });
            const findRepository = body.related_repositories.filter(repository => repository.status === 'released');
            body.related_repositories = JSON.stringify(body.related_repositories);
            let isComplete = repositoryNames.length === findRepository.length;
            console.log("Is Complete:", isComplete);
            const database = await getTrackerByRelease(body);
            // Run the fargate task if the release is complete
            if (isComplete) {
                await runFargateTask({
                    AWS_ACCESS_KEY_ID: event?.AWS_ACCESS_KEY_ID,
                    AWS_SECRET_ACCESS_KEY: event?.AWS_SECRET_ACCESS_KEY,
                    AWS_DEFAULT_REGION: event?.AWS_DEFAULT_REGION,
                    RELEASE_NAME: nextRelease.name,
                    S3_BUCKET_NAME: process.env.S3_BUCKET_NAME,
                    DOCKER_IMAGE: process.env.IMAGE_DOCKER,
                });
                if (database.length === 0) await insertDatabaseForDb(body);
                return {
                    statusCode: 200,
                    body: {
                        message: `Automation executed successfully`
                    }
                };
            }
            // Insert the database if the release is not complete
            if (database.length === 0) {
                const insertedDatabase = await insertDatabaseForDb(body);
                console.log("Database inserted:", insertedDatabase);
            } else if (database.length > 0) {
                const findDatabase = database[0];
                console.log("Find Database:", findDatabase);
                console.log("Body:", body);
                const updatedDatabase = await updateDatabaseForDb(body);
                console.log("Database updated:", updatedDatabase);
            }
        } catch (error) {
            console.error("Error:", error);
            await sendNotification(`Error: ${error}`);
        }
        console.log("Evento recibido de CloudFormation:", JSON.stringify(event));
        console.log("Lambda invocada exitosamente para la stack:", stack?.stack);
        return {
            statusCode: 200,
            body: {
                message: `Lambda invocada exitosamente para la stack: ${stack?.stack}`
            }
        };
    } else if (!stack) {
        return {
            statusCode: 200,
            body: {
                message: `Error: Stack no encontrada: ${event?.stack}`
            }
        };
    }
};