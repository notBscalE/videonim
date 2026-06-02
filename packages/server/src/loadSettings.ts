/** Loads config/<environment>.yaml and resolves it into Settings (cached). */

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import yaml from 'js-yaml'

import { get_environment, resolve_settings, type RawConfig, type Settings } from './config'

let cached_settings: Settings | null = null

export function get_settings(): Settings {
  if (cached_settings) return cached_settings

  // Pick the file for the active environment.
  const environment = get_environment()

  // config/ ships alongside dist/ in the package (and alongside src/ in dev).
  const module_dir = path.dirname(fileURLToPath(import.meta.url))
  const config_file = path.resolve(module_dir, '..', 'config', `${environment}.yaml`)
  if (!fs.existsSync(config_file)) {
    throw new Error(`Config file not found for environment '${environment}': ${config_file}`)
  }

  // Parse YAML and overlay environment variables / validate secrets.
  const raw_config = (yaml.load(fs.readFileSync(config_file, 'utf8')) ?? {}) as RawConfig
  cached_settings = resolve_settings(raw_config, environment)
  return cached_settings
}
