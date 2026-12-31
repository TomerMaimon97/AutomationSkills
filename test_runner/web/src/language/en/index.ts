import { about } from "./about";
import { actions, common, counts, errors, units, values } from "./common";
import { company } from "./company";
import { dashboard } from "./dashboard";
import { detective } from "./detective";
import { integrations } from "./integrations";
import { launcher } from "./launcher";
import { plans } from "./plans";
import { records } from "./records";
import { runs } from "./runs";
import { services } from "./services";
import { shell } from "./shell";

/** Every text of the website. Its shape is what each other language must fill. */
export const en = {
  about,
  actions,
  common,
  company,
  counts,
  dashboard,
  detective,
  errors,
  integrations,
  launcher,
  plans,
  records,
  runs,
  services,
  shell,
  units,
  values,
};

export type Texts = typeof en;
