"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

const NAV = [
  { href: "/capital-markets/", label: "Capital Markets" },
  { href: "/investment-research/", label: "Research" },
  { href: "/quantitative-research/", label: "Quant" },
  { href: "/portfolio-analytics/", label: "Portfolio" },
  { href: "/financial-technology/", label: "FinTech" },
  { href: "/skills/", label: "Skills" },
  { href: "/about/", label: "About" },
  { href: "/contact/", label: "Resume & Contact" },
];

/** Theme is stored per visitor; storage can be unavailable (private mode), so every access is guarded. */
function readTheme(): "dark" | "light" {
  try {
    return localStorage.getItem("theme") === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

export default function SiteHeader() {
  const pathname = usePathname() ?? "/";
  const [open, setOpen] = useState(false);
  const [theme, setTheme] = useState<"dark" | "light">("dark");

  useEffect(() => setTheme(readTheme()), []);
  useEffect(() => setOpen(false), [pathname]);

  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.dataset.theme = next;
    try {
      localStorage.setItem("theme", next);
    } catch {
      /* storage unavailable: theme still changes for this visit */
    }
  }

  return (
    <header className={`site-header${open ? " nav-open" : ""}`}>
      <div className="container">
        <Link href="/" className="brand">
          Tarun Kumar <span>· markets &amp; technology</span>
        </Link>
        <nav className="nav" id="site-nav" aria-label="Main">
          {NAV.map((item) => (
            <Link key={item.href} href={item.href} aria-current={pathname.startsWith(item.href) ? "page" : undefined}>
              {item.label}
            </Link>
          ))}
        </nav>
        <div className="header-actions">
          <button className="icon-btn" type="button" onClick={toggleTheme} aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}>
            {theme === "dark" ? "Light" : "Dark"}
          </button>
          <button className="icon-btn nav-toggle" type="button" aria-expanded={open} aria-controls="site-nav" onClick={() => setOpen(!open)}>
            Menu
          </button>
        </div>
      </div>
    </header>
  );
}
