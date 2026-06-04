// Secretos gestionados con: pnpm sst secret set <Nombre> "<valor>" --stage <stage>
// NUNCA viven en el repo. Las credenciales de Progrentis y el id de la Knowledge Base
// se inyectan al servicio como variables de entorno (ver agents-service.ts).
//
//   ProgrentisUser           -> usuario DNN para Digest (boletinjson)
//   ProgrentisPass           -> clave DNN para Digest
//   ProgrentisSessionCookie  -> cookie de sesión para la fuente maestra (temporal;
//                               sustituir por token de servicio acordado con Integra)
//   KnowledgeBaseId          -> id de la Bedrock Knowledge Base (S3 Vectors)

export const progrentisUser = new sst.Secret("ProgrentisUser");
export const progrentisPass = new sst.Secret("ProgrentisPass");
export const progrentisSessionCookie = new sst.Secret("ProgrentisSessionCookie");
export const knowledgeBaseId = new sst.Secret("KnowledgeBaseId");
