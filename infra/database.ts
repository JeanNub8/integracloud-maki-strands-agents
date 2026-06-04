export const chatSessionsTable = new sst.aws.Dynamo("ChatSessions", {
  fields: {
    sessionId: "string",
    updatedAt: "number",
  },
  primaryIndex: { hashKey: "sessionId" },
  globalIndexes: {
    byUpdated: { hashKey: "sessionId", rangeKey: "updatedAt" },
  },
  ttl: "updatedAt",
});
