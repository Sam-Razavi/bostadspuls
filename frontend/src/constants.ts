import counties from "./assets/sweden-counties.json";
import type { PropertyType } from "./api/client";

export const SWEDEN = "SE";

export const PROPERTY_TYPES: Record<PropertyType, string> = {
  house: "Houses",
  apartment: "Apartments",
  holiday_home: "Holiday homes",
};

export const COUNTIES = counties.features
  .map((f) => f.properties)
  .sort((a, b) => a.name.localeCompare(b.name, "sv"));
