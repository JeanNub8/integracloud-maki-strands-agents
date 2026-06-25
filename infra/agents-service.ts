import { chatSessionsTable } from "./database";
import {
  progrentisUser,
  progrentisPass,
  progrentisSessionCookie,
  knowledgeBaseId,
} from "./secrets";

// Arquitectura serverless: el agente corre en AWS Lambda (cero costo en idle) y se expone
// con una Function URL publica (reemplaza Fargate + ALB). FastAPI se adapta con Mangum.
//
// El paquete de despliegue (build/lambda) se construye aparte con las dependencias compiladas
// para Linux x86_64 (ver scripts/build-lambda). Se usa un recurso Lambda nativo en vez del
// builder de Python de SST porque ese builder no empaqueta correctamente en Windows.

const role = new aws.iam.Role("MakiAgentRole", {
  assumeRolePolicy: JSON.stringify({
    Version: "2012-10-17",
    Statement: [
      {
        Action: "sts:AssumeRole",
        Effect: "Allow",
        Principal: { Service: "lambda.amazonaws.com" },
      },
    ],
  }),
});

new aws.iam.RolePolicyAttachment("MakiAgentBasicExec", {
  role: role.name,
  policyArn:
    "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole",
});

new aws.iam.RolePolicy("MakiAgentPolicy", {
  role: role.id,
  policy: chatSessionsTable.arn.apply((tableArn) =>
    JSON.stringify({
      Version: "2012-10-17",
      Statement: [
        {
          Effect: "Allow",
          Action: [
            "bedrock:InvokeModel",
            "bedrock:InvokeModelWithResponseStream",
            "bedrock:Retrieve",
          ],
          Resource: "*",
        },
        {
          Effect: "Allow",
          Action: [
            "aws-marketplace:ViewSubscriptions",
            "aws-marketplace:Subscribe",
          ],
          Resource: "*",
        },
        {
          Effect: "Allow",
          Action: [
            "dynamodb:GetItem",
            "dynamodb:PutItem",
            "dynamodb:UpdateItem",
            "dynamodb:DeleteItem",
            "dynamodb:Query",
          ],
          Resource: [tableArn, `${tableArn}/index/*`],
        },
        {
          // Envío de correos de escalamiento a soporte (tool escalar_a_soporte)
          Effect: "Allow",
          Action: ["ses:SendEmail", "ses:SendRawEmail"],
          Resource: "*",
        },
      ],
    })
  ),
});

export const agent = new aws.lambda.Function("MakiAgent", {
  runtime: "python3.12",
  handler: "lambda_handler.handler",
  code: $asset("build/lambda"),
  role: role.arn,
  timeout: 90,
  memorySize: 1536,
  architectures: ["x86_64"],
  environment: {
    variables: {
      TABLE_NAME: chatSessionsTable.name,
      BEDROCK_MODEL_ID: "us.anthropic.claude-haiku-4-5-20251001-v1:0",
      PROGRENTIS_BASE_URL: "https://temp.progrentis.net",
      PROGRENTIS_USER: progrentisUser.value,
      PROGRENTIS_PASS: progrentisPass.value,
      PROGRENTIS_SESSION_COOKIE: progrentisSessionCookie.value,
      KNOWLEDGE_BASE_ID: knowledgeBaseId.value,
      // Escalamiento a soporte por correo (AWS SES). Al desplegar en la cuenta del cliente,
      // cambiar SOLO estos dos valores (ver guía de deploy):
      SES_SENDER: "daniel7byte@gmail.com", // PROD: "no-reply@progrentis.com" (identidad @progrentis.com verificada con DKIM)
      SUPPORT_EMAIL: "jeank1415@gmail.com", // PROD: "soporte@progrentis.com"
    },
  },
});

// CORS lo maneja FastAPI (CORSMiddleware en main.py). No se configura CORS en la
// Function URL para evitar que ambos agreguen `Access-Control-Allow-Origin` y el
// navegador reciba el header duplicado ("*, *").
export const agentUrl = new aws.lambda.FunctionUrl("MakiAgentUrl", {
  functionName: agent.name,
  authorizationType: "NONE",
});

new aws.lambda.Permission("MakiAgentUrlPermission", {
  action: "lambda:InvokeFunctionUrl",
  function: agent.name,
  principal: "*",
  functionUrlAuthType: "NONE",
});
