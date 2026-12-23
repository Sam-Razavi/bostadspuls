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

export const countyName = (code: string) => COUNTIES.find((c) => c.code === code)?.name ?? code;

/** SCB has no apartment prices per municipality. */
export const MUNICIPAL_TYPES: { value: PropertyType; label: string }[] = [
  { value: "house", label: PROPERTY_TYPES.house },
  { value: "holiday_home", label: PROPERTY_TYPES.holiday_home },
];
