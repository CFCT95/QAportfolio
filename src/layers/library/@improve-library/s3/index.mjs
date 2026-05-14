import path from 'path'
import AWS from 'aws-sdk'
AWS.config.update({ region: process.env.AWSREGION })

/**
 * Retorna el cliente ya configurado para realizar consultas a s3
 */
const s3Client = () => {
    try {
        const s3config = {
            accessKeyId: process.env.S3ACCESSKEYID,
            secretAccessKey: process.env.S3SECRETACCESSKEY,
        }
        if (process.env.STAGE === 'local') {
            s3config['endpoint'] = process.env.S3ENDPOINT;
            s3config['s3ForcePathStyle'] = true;
        }
        return new AWS.S3(s3config)
    } catch (error) {
        throw error
    }
}

/**
 * Lista los objetos que existen dentro de un bucket especificado.
 * 
 * @params  string    Bucket    Nombre del bucket
 * @params  string    Prefix    Prefijo por el cual filtrar
 */
export const listObjects = async (Bucket, Prefix = '') => {
    return await s3Client()
        .listObjects({ Bucket, Prefix })
        .promise()
        .then(data => data)
}

/**
 * Descarga un objeto desde s3
 *
 * @params string   Bucket
 * @params string   Key     ubicación del objeto
 */
export const getObject = async (Bucket, Key) => {
    return await s3Client()
        .getObject({ Bucket, Key })
        .promise()
        .then(data => data)
}

/**
 * Crea archivos en s3 a partir de un array con datos.
 *
 * Crea un archivo por cada elemento del array donde el contenido del elemento
 * es el contenido del archivo
 * 
 * @param   array   data    Array con datos para crear archivos
 * @param   string  bucket  Nombre del bucket donde subir los archivos
 * @param   string  prefix  "Carpeta" donde subir los archivos
 */
export const createS3Files = async (data, bucket, prefix) => {
    try {
        const s3 = await s3Client()

        // Delete all objects in the S3 bucket's folder
        const listResponse = await this.listObjects(bucket, prefix)
        if (listResponse.Contents.length > 0) {
            const deleteParams = {
                Bucket: bucket,
                Delete: {
                    Objects: listResponse.Contents.map((object) => ({ Key: object.Key })),
                },
            }
            await s3.deleteObjects(deleteParams).promise()
        }

        // Create a file for each element in the data array
        const digits = Math.ceil(Math.log10(data.length))
        for (let i = 0; i < data.length; i++) {
            const paddedIndex = (i + 1).toString().padStart(digits, '0')
            const filename = `${prefix}/event_${paddedIndex}.json`
            const content = JSON.stringify(data[i])
            const putParams = {
                Bucket: bucket,
                Key: filename,
                Body: content,
            }
            const response = await s3.putObject(putParams).promise()
        }
        return true
    } catch (error) {
        throw error
    }
}

/**
 * Mueve los archivos de una carpeta a otra dentro del bucket de s3
 *
 * @params  string    bucket        Nombre del bucket
 * @params  string    oldFolder     Ubicación actual del archivo
 * @params  string    newFolder     Nueva ubicación del archivo
 */
export const moveFolder = async (bucket, oldFolder, newFolder) => {
    try {
        const data = await this.listObjects(bucket, oldFolder)
        for (obj of data.Contents) {
            const oldKey = obj.Key
            const { base: filename } = path.parse(obj.Key)
            const newKey = `${newFolder}/${filename}`
            await this.moveObject(bucket, oldKey, newKey)
        }
        return true
    } catch (error) {
        throw error
    }
}

/**
 * Mueve un archivo de carpeta dentro del bucket de s3
 *
 * @params  string    bucket    Nombre del bucket
 * @params  string    oldKey    Ubicación actual del archivo
 * @params  string    newKey    Nueva ubicación del archivo
 */
export const moveObject = async (bucket, oldKey, newKey) => {
    try {
        const s3 = await s3Client()
        const copySource = `/${bucket}/${oldKey}`
        const copyParams = { Bucket: bucket, CopySource: copySource, Key: newKey }
        const deleteParams = { Bucket: bucket, Key: oldKey }
        await s3.copyObject(copyParams).promise()
        await s3.deleteObject(deleteParams).promise()
        return true
    } catch (error) {
        throw error
    }
}