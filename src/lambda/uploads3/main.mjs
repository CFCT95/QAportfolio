import { uploadFile } from "@improve-library/s3";

export const handler = async (event) => {
    try {
        const { key, body } = event;
        await uploadFile(process.env.S3_BUCKET_NAME, key, body);
        console.log(`File uploaded to S3: ${key}`);
        return {
            statusCode: 200,
            body: JSON.stringify({ message: "File uploaded to S3" }),
        };
    } catch (error) {
        console.error(error);
        return {
            statusCode: 500,
            body: JSON.stringify({ message: "Error uploading file to S3" }),
        };
    }
};