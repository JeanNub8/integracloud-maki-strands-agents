import { strandsService } from "./agents-service";

export const frontend = new sst.aws.StaticSite("MakiAgentFrontend", {
  path: "packages/frontend/",
  environment: {
    VITE_ApiGatewayURL: strandsService.url,
  },
  build: {
    command: "pnpm run build",
    output: "dist",
  },
  domain: "maki-integracloud.app.aiassistant.nub8.net",
});
