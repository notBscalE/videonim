/**
 * Configuration types + pure resolver.
 *
 * The active environment is chosen by ENVIRONMENT (local|test|preprod|prod);
 * empty/unset -> local. Non-secret settings come from config/<env>.yaml; secrets
 * and deploy overrides come ONLY from environment variables. Required secrets are
 * validated here so the app fails fast when something is missing.
 *
 * This module is pure (no fs / no import.meta) so it is safe to import anywhere,
 * including from `app.ts` (the published library entrypoint). File loading lives
 * in `loadSettings.ts`.
 */

// ── Environment ────────────────────────────────────────────────────────────
export const VALID_ENVIRONMENTS = ['local', 'test', 'preprod', 'prod'] as const
export type Environment = (typeof VALID_ENVIRONMENTS)[number]

/** Resolve the active environment name; empty/unset -> 'local'. */
export function get_environment(env: NodeJS.ProcessEnv = process.env): Environment {
  const raw_value = (env.ENVIRONMENT ?? '').trim().toLowerCase()
  const environment = raw_value || 'local'
  if (!VALID_ENVIRONMENTS.includes(environment as Environment)) {
    throw new Error(
      `Invalid ENVIRONMENT '${environment}'. Must be one of ${VALID_ENVIRONMENTS.join(', ')} (or empty for local).`,
    )
  }
  return environment as Environment
}

// ── Types ───────────────────────────────────────────────────────────────────
export interface Settings {
  environment: Environment
  db: {
    host: string
    port: number
    name: string
    user: string
    password: string
  }
  jwt: {
    secret: string
    algorithm: string
    expires_in_minutes: number
    issuer: string
  }
  cors_origins: string[]
  log_level: string
}

/** Raw shape of the YAML config files (all optional). */
export interface RawConfig {
  database?: { host?: string; port?: number; name?: string; user?: string }
  jwt?: { algorithm?: string; access_token_expire_minutes?: number; issuer?: string }
  cors?: { allowed_origins?: string[] }
  log_level?: string
}

// ── Resolver ──────────────────────────────────────────────────────────────────
/** Combine a parsed YAML config with environment variables into validated Settings. */
export function resolve_settings(
  raw_config: RawConfig,
  environment: Environment,
  env: NodeJS.ProcessEnv = process.env,
): Settings {
  const db_config = raw_config.database ?? {}
  const jwt_config = raw_config.jwt ?? {}

  const settings: Settings = {
    environment,
    db: {
      // Non-secret: yaml provides the default, env overrides (e.g. EC2 host).
      host: env.DB_HOST || db_config.host || 'localhost',
      port: Number(env.DB_PORT || db_config.port || 3306),
      name: env.DB_NAME || db_config.name || 'videonim',
      user: env.DB_USER || db_config.user || 'videonim',
      // Secret: env var only.
      password: env.DB_PASSWORD ?? '',
    },
    jwt: {
      // Secret: env var only.
      secret: env.JWT_SECRET ?? '',
      algorithm: jwt_config.algorithm ?? 'HS256',
      expires_in_minutes: Number(jwt_config.access_token_expire_minutes ?? 60),
      issuer: jwt_config.issuer ?? 'videonim',
    },
    cors_origins: raw_config.cors?.allowed_origins ?? [],
    log_level: String(raw_config.log_level ?? 'INFO').toUpperCase(),
  }

  // Fail fast when a required secret is missing.
  const missing_secrets: string[] = []
  if (!settings.jwt.secret) missing_secrets.push('JWT_SECRET')
  if (!settings.db.password) missing_secrets.push('DB_PASSWORD')
  if (missing_secrets.length > 0) {
    throw new Error(
      `Missing required secret environment variable(s): ${missing_secrets.join(', ')}. ` +
        'Provide them via the environment (see .env.example).',
    )
  }

  return settings
}
