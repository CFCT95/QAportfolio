import knex from 'knex'
import { sendNotification } from './model.mjs';
import { ECSClient, RunTaskCommand } from '@aws-sdk/client-ecs';

const createKnexInstance = (host) => knex({
    client: 'mysql2',
    connection: {
        host,
        user: process.env.DBUSER,
        password: process.env.DBPASSWORD,
        database: process.env.DBNAME,
        dateStrings: true,
        charset: 'utf8mb4'
    },
    debug: (process.env.NODE_ENV !== 'production')
})

export const improveRead = createKnexInstance(process.env.DBHOST_READ)
export const improveWrite = createKnexInstance(process.env.DBHOST)

/**
 * Function to get the next release
 * @param {Object} releases - Object with the releases
 * @returns {Object} - Object with the next release
 */
export const getNextRelease = (releases) => {
    const hoy = new Date();
    hoy.setHours(0, 0, 0, 0);

    const releasesFuturos = releases
        .filter(r => {
            if (!r.releaseDate) return false;
            const fechaRelease = new Date(r.releaseDate);
            return fechaRelease >= hoy;
        })
        .sort((a, b) => {
            return new Date(a.releaseDate) - new Date(b.releaseDate);
        });

    return releasesFuturos[0] || null;
};

/**
 * Function to format the notification message
 * @param {Object} stack - Object with the stack
 * @param {Object} nextRelease - Object with the next release
 * @param {Object} issues - Object with the issues
 * @param {Object} repositoryNames - Object with the repository names
 * @returns {Object} - Object with the notification message
 */
export const formatNotificationMessage = (stack, nextRelease, issues, repositoryNames) => {
    const formatAsList = (items) => {
        if (!items || items.length === 0) return '   (No hay items)';
        return items.map(item => `   • ${item}`).join('\n');
    };
    const issuesKeys = [...new Set(issues.map(issue => issue.key))];
    const repositoryNamesList = [...new Set(repositoryNames.map(r => r.repositoryName).filter(Boolean))];
    const branchNamesList = [...new Set(repositoryNames.map(r => r.branchName).filter(Boolean))];

    const issuesList = formatAsList(issuesKeys);
    const repoList = formatAsList(repositoryNamesList);
    const branchList = formatAsList(branchNamesList);

    const notificationMessage = `*Stack*: ${stack}
*Release a revisar:* ${nextRelease.name}
*Tickets asociados:* ${issues.length}
*Issues Keys:*
${issuesList}
*Repositorios asociados:*
${repoList}
*Ramas asociadas:*
${branchList}
`;
    return notificationMessage;
};

/**
 * Function to run the fargate task
 * @param {Object} params
 * @param {string} [params.DOCKER_IMAGE] - Imagen completa con tag (ej: 123456789.dkr.ecr.us-east-1.amazonaws.com/automation-improve-dev:2.0.0). Si se omite, se usa la imagen de la Task Definition (SSM imageDocker).
 * @returns {Object} - Response from ECS
 */
export const runFargateTask = async ({
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    AWS_DEFAULT_REGION,
    RELEASE_NAME,
    EXECUTION_NAME = "IMPR-1057",
    S3_BUCKET_NAME,
    DOCKER_IMAGE,
    GOOGLE_CHAT_WEBHOOK_URL,
}) => {
    try {
        const client = new ECSClient({
            region: AWS_DEFAULT_REGION,
        });

        const containerOverride = {
            name: process.env.CONTAINER_DEFINITION_NAME,
            environment: [
                { name: "AWS_ACCESS_KEY_ID", value: AWS_ACCESS_KEY_ID },
                { name: "AWS_SECRET_ACCESS_KEY", value: AWS_SECRET_ACCESS_KEY },
                { name: "AWS_DEFAULT_REGION", value: AWS_DEFAULT_REGION },
                { name: "RELEASE_NAME", value: RELEASE_NAME },
                { name: "EXECUTION_NAME", value: EXECUTION_NAME },
                { name: "S3_BUCKET_NAME", value: S3_BUCKET_NAME },
                { name: "S3_REGION", value: AWS_DEFAULT_REGION },
                { name: "BROWSER", value: "chromium" },
                { name: "HEADLESS", value: "True" },
                { name: "TIMEOUT", value: "30000" },
                { name: "GOOGLE_CHAT_WEBHOOK_URL", value: GOOGLE_CHAT_WEBHOOK_URL },
                { name: "QA_USER_PROFESOR", value: process.env.QA_USER_PROFESOR},
                { name: "PASSWORD_CRISTIAN", value: process.env.PASSWORD_CRISTIAN},
                { name: "PLATFORM_URL_PRO", value: "https://platform.edu21-improve.com"},
                { name: "BACKOFFICE_URL_PRO", value: "https://backoffice.edu21-improve.com"},
                { name: "PLATFORM_URL_QA", value: "https://qa-platform.edu21-improve.com"},
                { name: "BACKOFFICE_URL_QA", value: "https://qa-backoffice.edu21-improve.com"},
                { name: "PLATFORM_URL_PRU", value: "https://pru-platform.edu21-improve.com"},
                { name: "BACKOFFICE_URL_PRU", value: "https://pru-backoffice.edu21-improve.com"},
            ],
        };
        if (DOCKER_IMAGE) {
            containerOverride.image = DOCKER_IMAGE;
        }

        const command = new RunTaskCommand({
            cluster: process.env.ECS_CLUSTER_NAME,
            taskDefinition: process.env.ECS_TASK_ARN,
            launchType: "FARGATE",
            networkConfiguration: {
                awsvpcConfiguration: {
                    subnets: [process.env.ECS_SUBNET_1, process.env.ECS_SUBNET_2],
                    securityGroups: [process.env.ECS_SECURITY_GROUP],
                    assignPublicIp: "DISABLED"
                }
            },
            overrides: {
                containerOverrides: [containerOverride]
            }
        });

        const response = await client.send(command);
        console.log("Task lanzada con éxito. Task ARN:", response.tasks[0].taskArn);
    } catch (error) {
        console.error("Error al lanzar la task:", error);
        await sendNotification(`Error al lanzar la task: ${error}`);
    }
};