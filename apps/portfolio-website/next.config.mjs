/** Static export: `next build` writes plain HTML/CSS/JS to out/, hostable anywhere.
 *  On GitHub Pages the site lives under /<repo-name>, so the deploy workflow sets PAGES_BASE_PATH. */
const basePath = process.env.PAGES_BASE_PATH || "";
const nextConfig = {
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
  reactStrictMode: true,
  basePath,
  env: { NEXT_PUBLIC_BASE_PATH: basePath },
};
export default nextConfig;
