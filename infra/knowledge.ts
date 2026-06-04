// Bucket S3 con el corpus oficial de Progrentis (fundamento, catálogo de destrezas,
// interpretación del boletín, partes de la analítica, recomendaciones por consola, etc.)
// que alimenta la Amazon Bedrock Knowledge Base con índice S3 Vectors.
//
// Nota: la Knowledge Base (con su índice S3 Vectors, modelo de embeddings y data source
// apuntando a este bucket) se crea aparte (consola o módulo Pulumi dedicado) y su id se
// guarda en el secreto `KnowledgeBaseId`. Aquí solo provisionamos el bucket del corpus.

export const kbBucket = new sst.aws.Bucket("ProgrentisKbCorpus");
