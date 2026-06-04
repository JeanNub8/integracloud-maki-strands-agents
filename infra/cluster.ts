// La cuenta llegó al límite de VPCs en us-east-1, así que reutilizamos una VPC existente
// en lugar de crear una nueva. vpc-04651d7fd19162d18 = nub8-chatbot-agent-prod, una VPC
// creada por SST (subnets pública/privada en 2 AZ) que ya corre un servicio Fargate, por lo
// que su salida a internet está probada. Para crear una propia haría falta subir el límite
// de VPCs o liberar una.
export const vpc = sst.aws.Vpc.get("MakiVpc", "vpc-04651d7fd19162d18");
export const cluster = new sst.aws.Cluster("ChatbotCluster", { vpc });
