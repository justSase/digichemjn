# Chapter 2: one figure with one slider. Left the cuvette (how much light gets through), right A over c.
info = note_box("A photometer sends light through the solution and measures how much of it arrives. The figure shows both: "
                "the cuvette with the light and the absorbance that belongs to it.")

def _render_c02(c=0.10):
    A = 5.0 * c
    # two fields of one grid: on the phone the build puts them below each other (a field added by hand gets no phone version)
    fig, (b, ax) = plt.subplots(1, 2, figsize=(6.6, 4.1), gridspec_kw={"width_ratios": [33, 46]})
    fig.subplots_adjust(left=.01, right=.96, top=.95, bottom=.26, wspace=.405)
    theme_axes(ax)
    ax.set_xlim(0, 0.2); ax.set_ylim(0, 1.05)
    ax.set_xticks([0, 0.1, 0.2]); ax.set_yticks([0.5, 1])
    ax.plot([0, 0.2], [0, 1.0], color=PAL["z2"], lw=2.4)
    ax.plot([c, c], [0, A], color=PAL["ghost"], lw=1.2, ls=":")
    ax.plot([c], [A], "o", color=PAL["sum"], ms=10, zorder=5)
    ax.set_xlabel("c in mmol/L", labelpad=14); ax.set_ylabel("A", labelpad=12)
    b.set_xlim(0, 10); b.set_ylim(0, 10); b.axis("off")
    b.add_patch(plt.Rectangle((0, 4.1), 3.2, 1.8, facecolor=PAL["warn"], edgecolor="none", alpha=.95))
    b.add_patch(plt.Rectangle((6.8, 4.1), 3.2, 1.8, facecolor=PAL["warn"], edgecolor="none", alpha=max(.04, .95 * 10 ** -A)))
    b.add_patch(plt.Rectangle((3.2, 1.2), 3.6, 6.6, facecolor=PAL["z2"], edgecolor="none", alpha=min(.95, .06 + .85 * A)))
    b.plot([3.2, 3.2, 6.8, 6.8], [9.0, 1.2, 1.2, 9.0], color=PLOT_INK, lw=2.0, solid_joinstyle="round")
    return fig

def _read_c02(c=0.10):
    A = 5.0 * c
    return readout([("A", "%.2f" % A),
                    (_nbL("light that gets through", "Licht, das durchkommt"), "%.0f %%" % (100 * 10 ** -A))])

viz = [viz_intro_box("", "Left, light passes through the cuvette. Right, the point shows the absorbance. Move <b>c</b> and watch both.")]
viz += slider_plot(_render_c02, {"c": FloatSlider(value=0.10, min=0, max=0.2, step=0.01, readout_format=".2f", description="c")},
                   readout_fn=_read_c02)

interp = interpretation_box("The absorbance grows evenly with the concentration. The light does not: at A = 1 only a tenth of it gets through.")

build_chapter(2, "More dye, less light", figure="Cuvette and absorbance", info=info, viz=viz, interp=interp)
