import { chatSessionsTable } from "./database";
import {
  progrentisUser,
  progrentisPass,
  progrentisSessionCookie,
  knowledgeBaseId,
} from "./secrets";

// Arquitectura serverless: el agente corre en AWS Lambda (cero costo en idle) y se expone
// con una Function URL pública (reemplaza Fargate + ALB). FastAPI se adapta con Mangum.
export const agent = new sst.aws.Function("MakiAgent", {
  handler: "packages/functions/src/chatbot/lambda_handler.handler",
  runtime: "python3.12",
  url: true,
  timeout: "90 seconds",
  memory: "1536 MB",
  link: [chatSessionsTable],
  environment: {
    TABLE_NAME: chatSessionsTable.name,
    BEDROCK_MODEL_ID: "us.anthropic.claude-haiku-4-5-20251001-v1:0",
    PROGRENTIS_BASE_URL: "https://temp.progrentis.net",
    PROGRENTIS_USER: progrentisUser.value,
    PROGRENTIS_PASS: progrentisPass.value,
    PROGRENTIS_SESSION_COOKIE: progrentisSessionCookie.value,
    KNOWLEDGE_BASE_ID: knowledgeBaseId.value,
  },
  permissions: [
    { actions: ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream", "bedrock:Retrieve"], resources: ["*"] },
    { actions: ["aws-marketplace:ViewSubscriptions", "aws-marketplace:Subscribe"], resources: ["*"] },
  ],
});
