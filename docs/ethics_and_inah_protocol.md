# Heritage Protection, Legal Compliance, and INAH Disclosure Protocol

## 1. Legal and Ethical Basis

All archaeological monuments and zones in Mexico are federal property protected under the *Ley Federal sobre Monumentos y Zonas Arqueologicos, Artisticos e Historicos* (administered by the *Instituto Nacional de Antropologia e Historia*, INAH).

Following international archaeological remote-sensing standards (including *Antiquity* and *Science* publication policies for Mesoamerican LiDAR):
- **No exact WGS84 or UTM coordinates** for unexcavated candidate sites are published in this repository.
- **No raw georeferenced GeoTIFFs (`.tif`), point clouds (`.laz`), or specific flightline/tile filenames** that enable trivial spatial pinpointing are included.
- **Relative elevation scales** (zeroed to local tile minimum) and **relative meter axes** replace absolute sea-level elevations and geographic graticules on all public candidate figures.

## 2. Confidential Verification Workflow

Unredacted coordinates, transect IDs, and 0.33 m georeferenced crops are transmitted solely through private, confidential correspondence to:
1. **Centro INAH Quintana Roo** (for verification of Site A and Site C against the non-public *Registro Publico*).
2. **Centro INAH Campeche** (for verification of Site B against the non-public *Registro Publico*).
3. **Credentialed Maya remote-sensing researchers** (upon institutional request, subject to non-disclosure of coordinates).

## 3. Verifiable Priority Commitment

To document the author's exact date of discovery (`2026-12-07`) without exposing site locations, the unredacted coordinate dossier is committed via SHA-256:

```text
SHA-256: a843dadfde61163e1294fbbd45ecde652d22d027543eb1e4f9591126ed95028a
```

This hash allows INAH officials or journal editors to verify deterministically that the exact coordinates transmitted privately match the sealed record archived on December 7, 2026.
