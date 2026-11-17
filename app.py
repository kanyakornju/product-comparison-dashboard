import matplotlib
matplotlib.use("Agg") #draw plots without window
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from shiny import App, reactive, render, ui
import analysis as a


df = a.load_data()
PRODUCTS = a.product_order(df)
LIKING_RANGE = (int(df["Overall_Liking"].min()), int(df["Overall_Liking"].max()))
INTENT_RANGE = (int(df["Purchase_Intent"].min()), int(df["Purchase_Intent"].max()))

CARD_HEIGHT = "610px"  # fix card size
PLOT_HEIGHT = "330px"
BLUE, RED = "#0051e8", "#810000"
BAR_COLOURS = ["#4183ff", "#003fb4", "#001845"]
PRODUCT_COLOURS = dict(zip(PRODUCTS, BAR_COLOURS))
MEASURE_LABELS = {"Overall_Liking": "Overall Liking","Purchase_Intent": "Purchase Intent"}

CSS = """
.card-note { font-size: 0.85rem; color: #555; margin-bottom: 0.25rem; }
.empty-note { padding: 1rem; margin: 1rem 0; border-left: 4px solid #e08e45;
              background: #fdf3e9; font-size: 1.05rem; }
.scroll-area { overflow: auto; height: 100%; }
"""

def empty_figure(message=a.EMPTY_MSG):
    fig, ax = plt.subplots()
    ax.axis("off")
    ax.text(0.5, 0.5, message, ha="center", va="center", wrap=True, fontsize=13)
    return fig

def empty_note(message=a.EMPTY_MSG):
    """show the message when there is nothing to display"""
    return ui.div(message, class_="empty-note")

def format_p(p):
    """show very small p-values as < 0.0001 instead of 0.0000."""
    if pd.isna(p):
        return "n/a"
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"

filter_top = ui.card(
    ui.layout_columns(
        ui.input_selectize(id = "products", label = "Product", choices=PRODUCTS, selected=PRODUCTS, multiple = True),
        ui.input_slider(id = "liking", label = "Overall Liking Score", min = LIKING_RANGE[0], max = LIKING_RANGE[1], value = LIKING_RANGE, step = 1),
        ui.input_slider(id = "intent", label = "Purchase Intent Score", min = INTENT_RANGE[0], max = INTENT_RANGE[1], value = INTENT_RANGE, step = 1),
    )
)

card_mean = ui.card(
    ui.card_header("Mean Scores"),
    ui.input_radio_buttons("measure", "Measure", choices= MEASURE_LABELS , inline = True, width = "100%"),
    ui.output_plot("mean_plot", height=PLOT_HEIGHT), 
    height=CARD_HEIGHT

)

card_topbox = ui.card(
    ui.card_header("Top box %"),
    ui.div("Top box: Overall Liking 7-9; Purchase Intent 4 or 5", class_="card-note"),
    ui.output_plot("topbox_plot", height=PLOT_HEIGHT),
    height=CARD_HEIGHT
)

card_descriptors = ui.card(
    ui.card_header("Descriptors (% of 1s)"),
    ui.div(ui.output_ui("descriptor_table"), class_="scroll-area"),
    height = CARD_HEIGHT

)

card_superior = ui.card(
    ui.card_header("Product Superior"),
    ui.div(ui.output_ui("superior_result"), class_="scroll-area"),
    height=CARD_HEIGHT,
)


app_ui = ui.page_fluid(ui.tags.style(CSS),
                       ui.h2("Chocolate Product comparison"),
                       filter_top, 
                       ui.layout_columns(card_mean, card_topbox,card_descriptors, card_superior, col_widths=(6, 6, 6, 6)),
                       title="Chocolate Product comparison")

def server(input, output, session):
    @reactive.calc
    def filter_all():
        return a.filter_data(df, input.products(), input.liking(), input.intent())
    
    @render.plot
    def mean_plot():
        f = filter_all()
        if f.empty:
            return empty_figure()
        measure = input.measure() #Liking or Intent
        label = MEASURE_LABELS[measure]
        means = a.mean_score(f, measure)
        fig, ax = plt.subplots()
        bars = ax.bar(means.index, means.values, color=[PRODUCT_COLOURS[p] for p in means.index])
        ax.bar_label(bars, fmt="%.2f", padding=2)
        ax.set_ylim(0, df[measure].max())  # bars start at zero
        ax.set_xlabel("Product").set_fontsize("9")
        ax.set_ylabel(f"Average {label}").set_fontsize("9")
        ax.set_title(f"Average {label} by product").set_fontsize("9")
        return fig

    @render.plot
    def topbox_plot():
        f = filter_all()
        if f.empty:
            return empty_figure()
        
        pct = a.top_box_pct(f)
        x, width = np.arange(len(pct)), 0.38
        fig, ax = plt.subplots()
        for offset, measure, color in [(-width / 2, "Overall_Liking", BLUE),
                                       (width / 2, "Purchase_Intent", RED)]:
            bars = ax.bar(x + offset, pct[measure], width, label=measure, color=color)
            ax.bar_label(bars, fmt="%.0f%%", padding=2)
        ax.set_xticks(x, pct.index)
        ax.set_ylim(0, 110)
        ax.set_xlabel("Product").set_fontsize("9")
        ax.set_ylabel(f"% of respondents in top box").set_fontsize("9")
        ax.legend(["Overall Liking", "Purchase Intent"], loc = "upper right")
        ax.set_title(f"% of respondents in top box by product").set_fontsize("9")
        ax.set

        return fig

    @render.ui
    def descriptor_table():
        f = filter_all()
        if f.empty:
            return empty_note()

        pct = a.descriptor_pct(f)
        pct.columns.name= "Descriptor"
        styled = (pct.style.format("{:.1f}%", na_rep="-")
                  .background_gradient(cmap="Blues", axis=None, vmin=0, vmax=100))
        return ui.HTML(styled.set_table_attributes('class="table table-sm"').to_html())
    
    @render.ui
    def superior_result():
        f = filter_all()
        if f.empty:
            return empty_note()
        result = a.superiority_test(f)
        if "message" in result:
            return empty_note(result["message"])

        text = "Superior" if result["superior"] else "Not superior"
        text_bg = "text-bg-success" if result["superior"] else "text-bg-secondary"
        table = pd.DataFrame([
            {"Compared with": t["other"],
             "Respondents": t["pairs"],
             "p-value": format_p(t["p_value"]),
             "Significant": "Yes" if t["p_value"] < a.ALPHA else "No"}
            for t in result["results"]
            ])
        return ui.div(
            ui.p(f"Highest mean Overall Liking: {result['best']} "
                 f"(mean {result['best_mean']:.2f})."),
            ui.h3(ui.span(text, class_=f"badge {text_bg}")), #show superior
            ui.p("Paired one-tailed t-tests, best product vs each other product "
                 "(significant when p < 0.05):", class_="card-note"),
            ui.HTML(table.to_html(index=False, classes="table table-sm", border=0, justify="left")),
        )
        

app = App(app_ui, server)