// Validate mounted plugins against the DSH version recorded in manifest.json.
// Compatibility declarations below are the checked package metadata snapshot.
const fs = require("node:fs");
const path = require("node:path");

const manifestPath = process.argv[2]
  ? path.resolve(process.argv[2])
  : path.resolve(__dirname, "..", "manifest.json");
const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
const HOST = manifest.dshVersion || manifest.dshVersions?.[0];
const dependencies = manifest.dependencies && !Array.isArray(manifest.dependencies)
  ? manifest.dependencies
  : {};
const officialBundles = new Set([
  "@deepseek-ai/dsh-base",
  "@deepseek-ai/dsh-web-app"
]);
const bundleSet = new Set(manifest.bundles || []);
const expectedPlugins = [
  "dshmarket",
  "dsh-flash-presets",
  "dsh-mobile-plugin",
  "dsh-better-sidebar",
  "billion-context",
  "dsh-windows-mcp",
  "dsh-whale-widget",
  "cremator-dsh",
  "dsh-blender-plugin",
  "@nanmicoder/dsh-agent-teams",
  "dsh-ptc-python-win"
];

if (!HOST) {
  throw new Error("manifest does not declare dshVersion or dshVersions[0]");
}
if (!manifest.version || !manifest.name) {
  throw new Error("manifest is missing name or version");
}


function parse(version) {
  const [core, prerelease = ""] = version.trim().split("-");
  return {
    numbers: core.split(".").map(Number),
    prerelease: prerelease ? prerelease.split(".") : []
  };
}

function comparePrerelease(left, right) {
  if (left.length === 0 && right.length === 0) return 0;
  if (left.length === 0) return 1;
  if (right.length === 0) return -1;
  for (let i = 0; i < Math.max(left.length, right.length); i++) {
    if (left[i] === undefined) return -1;
    if (right[i] === undefined) return 1;
    const leftNumeric = /^\d+$/.test(left[i]);
    const rightNumeric = /^\d+$/.test(right[i]);
    if (leftNumeric && rightNumeric && Number(left[i]) !== Number(right[i])) {
      return Number(left[i]) - Number(right[i]);
    }
    if (leftNumeric !== rightNumeric) return leftNumeric ? -1 : 1;
    if (left[i] !== right[i]) return left[i] < right[i] ? -1 : 1;
  }
  return 0;
}

function compare(left, right) {
  const a = parse(left);
  const b = parse(right);
  for (let i = 0; i < 3; i++) {
    if (a.numbers[i] !== b.numbers[i]) return a.numbers[i] - b.numbers[i];
  }
  return comparePrerelease(a.prerelease, b.prerelease);
}

function satisfies(version, range) {
  if (range.includes("||")) {
    return range.split("||").some((part) => satisfies(version, part.trim()));
  }
  const parts = range.trim().split(/\s+/).filter(Boolean);
  if (parts.length > 1) return parts.every((part) => satisfies(version, part));
  const term = parts[0] || "";
  if (term.startsWith(">=")) return compare(version, term.slice(2)) >= 0;
  if (term.startsWith(">")) return compare(version, term.slice(1)) > 0;
  if (term.startsWith("<=")) return compare(version, term.slice(2)) <= 0;
  if (term.startsWith("<")) return compare(version, term.slice(1)) < 0;
  if (term.startsWith("^")) {
    const base = term.slice(1);
    const [major, minor, patch] = base.split("-")[0].split(".").map(Number);
    const upper = major > 0
      ? `${major + 1}.0.0-0`
      : minor > 0
        ? `0.${minor + 1}.0-0`
        : `0.0.${patch + 1}-0`;
    return compare(version, base) >= 0 && compare(version, upper) < 0;
  }
  return compare(version, term) === 0;
}

const COMPATIBILITY = {
  "dshmarket": {
    peers: {
      "@deepseek-ai/dsh-settings": "^0.1.0-rc.7 || ^0.1.1-rc.2 || ^0.1.2-alpha.2 || ^0.2.0-rc.1 || ^0.2.1-alpha.3 || ^0.2.1-rc.1 || ^0.2.2-rc.1 || ^0.2.3-alpha.1 || ^0.3.0-alpha.1"
    }
  },
  "dsh-flash-presets": {
    engines: ">=0.2.1-rc.5",
    note: "Upstream verified DSH 0.3.0-alpha.1 / 0.3.0-rc.1 / 0.3.0-rc.2 (docs/版本与兼容性.md); the layer inserts the lean-v3 and plan-mode presets and was mounted on 0.3.0-rc.4 in this profile."
  },
  "dsh-mobile-plugin": {
    peers: {
      "@deepseek-ai/dsh-settings": "^0.1.1-rc.2 || ^0.2.0-rc.1 || ^0.2.1-rc.2 || ^0.2.2-rc.1 || ^0.2.3-alpha.1 || ^0.3.0-alpha.1",
      "@deepseek-ai/dsh-tools": "^0.1.1-rc.2 || ^0.2.0-rc.1 || ^0.2.1-rc.2 || ^0.2.2-rc.1 || ^0.2.3-alpha.1 || ^0.3.0-alpha.1"
    }
  },
  "dsh-better-sidebar": {
    engines: ">=0.3.0-rc.1 <0.4.0",
    note: "Upstream 0.35.1 requires DSH 0.3.0-rc.1+ and every @deepseek-ai peer is ^0.3.0-rc.1; mounted on 0.3.0-rc.4 in this profile."
  },
  "billion-context": {
    note: "No engines.dsh declaration (only engines.node >=20); ships its own dsh.bundle.patch.yml, mounted on DSH 0.3.0-rc.4 in this profile."
  },
  "dsh-windows-mcp": {
    note: "No engines.dsh / peer declaration (engines.node >=22 only); 0.2.24 upstream never mentions 0.3.0, so this pack keeps the 0.2.22 line. Bridge row ships disabled until the in-app installer runs."
  },
  "dsh-whale-widget": {
    note: "No DSH engine/peer declaration; client-only widget. 0.4.3 upstream does not mention 0.3.0, so this pack keeps 0.4.2."
  },
  "cremator-dsh": {
    peers: {
      "@deepseek-ai/dsh": ">=0.0.0-0"
    },
    note: "0.2.7 declares no engines.dsh; its only DSH declaration is the optional @deepseek-ai/dsh peer >=0.0.0-0, which admits 0.3.0-rc.4. Upstream benchmarks used DSH 0.2.3; included on the strength of that range plus isolated validation on 0.3.0-rc.4 in this profile."
  },
  "dsh-blender-plugin": {
    note: "No engines.dsh; peers are cordis >=4.0.0-rc <5 and dsh-llm/dsh-tools >=0.0.1-rc <2, whose strict semver prerelease rules do not formally admit 0.3.0-rc.4. Mounted on 0.3.0-rc.4 in this profile anyway (no 0.3.0-specific release exists upstream)."
  },
  "@nanmicoder/dsh-agent-teams": {
    engines: ">=0.1.2-alpha.2",
    note: "Peers are wildcard (*); upstream 0.1.34 release notes / compatibility.json list DSH 0.3.0-rc.1 as a supported preview host."
  },
  "dsh-ptc-python-win": {
    note: "No engines.dsh or DSH peer declaration (engines.node >=20 only); Windows CPython runtime provider that ships a ptc-python preset patch; mounted on 0.3.0-rc.4 in this profile and validated in isolation."
  }
};

const mountedNames = Object.keys(dependencies);
const mountedBundles = [...bundleSet].filter((name) => !officialBundles.has(name));
let failures = 0;
let warnings = 0;
const customBundles = (manifest.bundles || []).filter((name) => !officialBundles.has(name));
if (JSON.stringify(customBundles) !== JSON.stringify(expectedPlugins) ||
    JSON.stringify(Object.keys(dependencies)) !== JSON.stringify(expectedPlugins)) {
  failures++;
  console.error("\n!! this profile must contain exactly the declared plugins in the expected order");
}
const missingDependencies = mountedBundles.filter((name) => !dependencies[name]);
const extraDependencies = mountedNames.filter((name) => !bundleSet.has(name));
if (missingDependencies.length || extraDependencies.length) {
  failures++;
  console.error("\n!! manifest bundles/dependencies mismatch");
  if (missingDependencies.length) {
    console.error("  missing dependencies: " + missingDependencies.join(", "));
  }
  if (extraDependencies.length) {
    console.error("  dependencies not mounted: " + extraDependencies.join(", "));
  }
}

if (Array.isArray(manifest.dshVersions) && !manifest.dshVersions.includes(HOST)) {
  failures++;
  console.error("\n!! dshVersion is not included in dshVersions");
}

console.log("DSH host: " + HOST + " (manifest " + manifest.name + "@" + manifest.version + ")");
console.log("Manifest: " + manifestPath);
for (const name of mountedNames) {
  const version = dependencies[name];
  const declaration = COMPATIBILITY[name];
  console.log("\n=== " + name + "@" + version + " ===");
  if (!declaration) {
    failures++;
    console.log("  FAIL compatibility declaration: missing");
    continue;
  }
  const requirements = declaration.engines
    ? { "engines.dsh": declaration.engines }
    : declaration.peers || {};
  if (Object.keys(requirements).length === 0) {
    console.log("  INFO " + (declaration.note || "no DSH engine/peer declaration: compatibility unverified"));
    continue;
  }
  const unmet = Object.entries(requirements)
    .filter(([, range]) => !satisfies(HOST, range));
  for (const [field, range] of Object.entries(requirements)) {
    const ok = satisfies(HOST, range);
    if (ok) {
      console.log("  PASS " + field + ": " + range);
    } else if (declaration.knownIncompatibility) {
      console.log("  WARN " + field + ": " + range);
    } else {
      failures++;
      console.log("  FAIL " + field + ": " + range);
    }
  }
  if (unmet.length && declaration.knownIncompatibility) {
    warnings++;
    console.log("  >> known incompatibility: " + declaration.knownIncompatibility);
  } else {
    console.log("  >> " + (unmet.length ? "incompatible" : "compatible") + " with " + HOST);
  }
}

console.log(
  "\n==== mounted plugins: " + mountedNames.length +
  ", failures: " + failures +
  ", known-incompatibility warnings: " + warnings +
  " ====\n"
);
process.exitCode = failures === 0 ? 0 : 1;
