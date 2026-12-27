// Compiled by the guide plugin in web/content.ts.
declare module "*.md" {
  const page: ReturnType<typeof import("../content").guide>;
  export default page;
}
