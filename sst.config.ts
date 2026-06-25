/// <reference path="./.sst/platform/config.d.ts" />

export default $config({
  app(input) {
    return {
      name: "integracloud-maki-strands-agents",
      removal: input?.stage === "prod" ? "retain" : "remove",
      protect: ["prod"].includes(input?.stage ?? ""),
      home: "aws",
      providers: {
        aws: {
          region: "us-east-1",
        },
      },
    };
  },
  async run() {
    const database = await import("./infra/database");
    await import("./infra/secrets");
    const { kbBucket } = await import("./infra/knowledge");
    const { agentUrl } = await import("./infra/agents-service");

    return {
      TableName: database.chatSessionsTable.name,
      KbBucket: kbBucket.name,
      ServiceUrl: agentUrl.functionUrl,
    };
  },
});
