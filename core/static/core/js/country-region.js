document.addEventListener("DOMContentLoaded", () => {
  const countrySelect = document.getElementById("id_country");
  const regionSelect = document.getElementById("id_state_province");
  const helpText = document.getElementById("state-province-help");

  if (!countrySelect || !regionSelect) return;

  const initialRegion = regionSelect.value;
  const regionsUrl = countrySelect.dataset.regionsUrl;

  async function loadRegions(selectedRegion = "") {
    const countryCode = countrySelect.value;
    regionSelect.replaceChildren(new Option("Loading states/provinces…", ""));
    regionSelect.disabled = true;
    if (helpText) helpText.textContent = "";

    if (!countryCode) {
      regionSelect.replaceChildren(new Option("Select a country first", ""));
      return;
    }

    try {
      const url = new URL(regionsUrl, window.location.origin);
      url.searchParams.set("country", countryCode);
      const response = await fetch(url, { headers: { Accept: "application/json" } });
      if (!response.ok) throw new Error("Could not load states/provinces.");

      const { regions } = await response.json();
      regionSelect.replaceChildren(new Option("Select a state/province", ""));
      for (const region of regions) {
        const option = new Option(region.name, region.id);
        option.selected = String(region.id) === String(selectedRegion);
        regionSelect.add(option);
      }

      if (regions.length === 0) {
        regionSelect.replaceChildren(new Option("No states/provinces available", ""));
        if (helpText) helpText.textContent = "No states or provinces are listed for this country.";
      }
      regionSelect.disabled = false;
    } catch (error) {
      regionSelect.replaceChildren(new Option("Could not load states/provinces", ""));
      if (helpText) helpText.textContent = error.message;
    }
  }

  countrySelect.addEventListener("change", () => loadRegions());
  if (countrySelect.value) loadRegions(initialRegion);
  else regionSelect.disabled = true;
});
