## v2.3

**Breaking changes**
- Remove black and white from medium-contrast and high-contrast colorsets
- Reorder medium-contrast and high-contrast to match the order recommended by the technical notes
- Raise minimum python requirement to >= 3.11

- Fix pending deprecation warnings for `Colormap.set_bad` for matplotlib >= 3.11
- Fix `set_default_colors`: better detection of cycler line, avoiding possible duplicates

## v2.2

- Add 'nightfall' and 'incandescent' colormaps

## v2.1

- Colormaps mapping returns copies
- Fix `__main__` invocation

# v2.0

- Put color data in separate json file
- Change access: use dictionaries and make colorsets and colormaps accessible as
  module attributes. Discrete rainbow has its own dedicated function.
- Discrete colormaps are now ListedColormaps
- Register colormaps in matplotlib with "tol." prefix
- Add function to automatically change Matplotlib defaults colors.
- Add documentation
- Add basic tests
- Fix WhOrBr not being available as discrete

## v1.4
