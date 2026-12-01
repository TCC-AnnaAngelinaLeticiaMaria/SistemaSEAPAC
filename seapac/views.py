from .models import (
    Family,
    Subsystem,
    Project,
    Technician,
    FamilySubsystem,
    TimelineEvent,
    Municipality,
    FamilyRenda,
    Community,
    currentyear,
)
from .forms import (
    FamilyForm,
    ProjectForm,
    TechnicianForm,
    SubsystemForm,
    TimelineEventForm,
    FluxoForm,
    BaseFluxoFormSet,
    FamilyEditForm,
    ProjectEditForm,
    TechnicianEditForm,
    SubsystemEditForm,
    TimelineEventEditForm,
    ImportarPlanilha,
)
from usuarios.models import Agricultor
from django.contrib.auth.models import Group
from usuarios.decorators import group_required
from django.templatetags.static import static
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.template.loader import render_to_string
from django.utils.dateparse import parse_datetime
from django.utils.text import slugify
from django.core.paginator import Paginator
from .mixins import GroupRequireMixin
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.staticfiles import finders
from django.http import HttpResponse, HttpResponseBadRequest
from django.forms import formset_factory
from django.core.files.base import ContentFile
from .utils.svg_converter import converter_svg
from .utils.graficos import grafico_barrasVerticais, br_for_float, grafico_mix
from django.core.files.storage import default_storage
from django.conf import settings
from django.contrib import messages
from django.urls import reverse
from django.views import View
from django.db import transaction
from weasyprint import HTML, CSS
from pathlib import Path
import pandas as pd
import unicodedata
import secrets
import openpyxl
import re
import os

FOTOS_PRODUTOS = {
    "Carne": "img/subsystem_products/carne.svg",
    "Esterco": "img/subsystem_products/esterco.svg",
    "Animais para reprodução": "img/subsystem_products/animais_para_reproducao.svg",
    "Couro": "img/subsystem_products/couro.svg",
    "Pinto": "img/subsystem_products/pinto.svg",
    "Carne de aves": "img/subsystem_products/carne_de_aves.svg",
    "Ovo": "img/subsystem_products/ovo.svg",
    "Aves vivas": "img/subsystem_products/aves_vivas.svg",
    "Leite": "img/subsystem_products/leite.svg",
    "Touro": "img/subsystem_products/touro.svg",
    "Banana": "img/subsystem_products/banana.svg",
    "Acerola": "img/subsystem_products/acerola.svg",
    "Pinha": "img/subsystem_products/pinha.svg",
    "Graviola": "img/subsystem_products/graviola.svg",
    "Caju": "img/subsystem_products/caju.svg",
    "Goiaba": "img/subsystem_products/goiaba.svg",
    "Hortaliça": "img/subsystem_products/hortalica.svg",
    "Forragem": "img/subsystem_products/forragem.svg",
    "Mel": "img/subsystem_products/mel.svg",
    "Cera": "img/subsystem_products/cera.svg",
    "Geleia real": "img/subsystem_products/geleia_real.svg",
    "Própolis": "img/subsystem_products/propolis.svg",
    "Enxames": "img/subsystem_products/enxames.svg",
    "Coentro": "img/subsystem_products/coentro.svg",
    "Cebolinha": "img/subsystem_products/cebolinha.svg",
    "Pimentão": "img/subsystem_products/pimentao.svg",
    "Tomate": "img/subsystem_products/tomate.svg",
    "Tomate cereja": "img/subsystem_products/tomate_cereja.svg",
    "Beringela": "img/subsystem_products/beringela.svg",
    "Pimenta de cheiro": "img/subsystem_products/pimenta_de_cheiro.svg",
    "Repolho": "img/subsystem_products/repolho.svg",
    "Mamão": "img/subsystem_products/mamao.svg",
    "Coco": "img/subsystem_products/coco.svg",
    "Limão": "img/subsystem_products/limao.svg",
    "Milho": "img/subsystem_products/milho.svg",
    "Feijão": "img/subsystem_products/feijao.svg",
    "Jerimum": "img/subsystem_products/jerimum.svg",
    "Melancia": "img/subsystem_products/melancia.svg",
    "Feijão guandu": "img/subsystem_products/feijao_guandu.svg",
    "Fava": "img/subsystem_products/fava.svg",
    "Arroz": "img/subsystem_products/arroz.svg",
    "Amendoim": "img/subsystem_products/amendoim.svg",
    "Palma": "img/subsystem_products/palma.svg",
    "Moringa": "img/subsystem_products/moringa.svg",
    "Leucena": "img/subsystem_products/leucena.svg",
    "Gliricídia": "img/subsystem_products/gliricidia.svg",
    "Margaridão": "img/subsystem_products/margaridao.svg",
    "Capiaçu": "img/subsystem_products/capiacu.svg",
    "Hortelã": "img/subsystem_products/hortela.svg",
    "Cidreira": "img/subsystem_products/cidreira.svg",
    "Capim santo": "img/subsystem_products/capim_santo.svg",
    "Urucum": "img/subsystem_products/urucum.svg",
    "Tilápia": "img/subsystem_products/tilapia.svg",
    "Tambaqui": "img/subsystem_products/tambaqui.svg",
    "Camarão": "img/subsystem_products/camarao.svg",
    "Tulipa": "img/subsystem_products/tulipa.svg",
    "Composto orgânico": "img/subsystem_products/composto_organico.svg",
    "Biofertilizante": "img/subsystem_products/biofertilizante.svg",
    "EM4": "img/subsystem_products/em4.svg",
    "Doces": "img/subsystem_products/doces.svg",
    "Bolos": "img/subsystem_products/bolos.svg",
    "Queijos": "img/subsystem_products/queijos.svg",
    "Água para beber e cozinhar": "img/subsystem_products/agua.svg",
    "Água para produção": "img/subsystem_products/agua_para_producao.svg",
    "Água para o multiuso da UPF": "img/subsystem_products/agua_para_multiuso.svg",
    "Água para os animais": "img/subsystem_products/agua_para_os_animais.svg",
    "Biogás": "img/subsystem_products/biogas.svg",
    "Feno": "img/subsystem_products/feno.svg",
    "Semente": "img/subsystem_products/semente.svg",
    "Fruta desidratada": "img/subsystem_products/fruta_desidratada.svg",
}

FOTO_SUBSYS = {
    "UFPA": "img/fotos_subsistemas/UFPA.svg",
    "Mercado Externo": "img/fotos_subsistemas/mercado_externo.svg",
}

# **********************************
# *************TÉCNICOS*************
# **********************************

LEVEL_CHOICES = [(1, "Inicial"), (2, "Intermediario"), (3, "Avancado")]


# --------------DASHBOARD--------------
@never_cache
@login_required
@group_required("TECNICOS")
def dashboard(request):
    level = request.GET.get("nivel")
    query = request.GET.get("q")
    families = Family.objects.all()
    if query:
        families = families.filter(nome_titular__icontains=query)

    total_municipios = (
        Municipality.objects.filter(family__isnull=False).distinct().count()
    )
    total_families = Family.objects.count()
    total_tecnicos = Technician.objects.count()

    context = {
        "families": families,
        "total_families": total_families,
        "title": "Página Inicial - Dashboard",
        "query": query,
        "total_municipios": total_municipios,
        "total_tecnicos": total_tecnicos,
    }
    return render(request, "seapac/dashboard.html", context)


# --------------CRUD FAMILIAS (COMPLETO)--------------


def normalizarColunas(coluna_nome):
    coluna_nome = str(coluna_nome).strip().lower()

    coluna_nome = unicodedata.normalize("NFKD", coluna_nome)
    coluna_nome = "".join(
        caractere for caractere in coluna_nome if not unicodedata.combining(caractere)
    )

    return " ".join(coluna_nome.split())


def normalizar_contato(contato):
    if pd.isna(contato):
        return None

    contato = str(contato).strip()

    if contato.endswith(".0"):
        contato = contato[:-2]

    contato = re.sub(r"\D", "", contato)

    if not contato:
        return None

    if len(contato) != 11:
        return None

    return contato


def verificarCampos(dataFrame, campos):
    colunas = {}

    for coluna in dataFrame.columns:
        colunas[normalizarColunas(coluna)] = coluna

    for campo in campos:
        campo = normalizarColunas(campo)
        if campo in colunas:
            return colunas[campo]

    return None


class ImportarDadosExcel(LoginRequiredMixin, GroupRequireMixin, View):
    allowed_groups = ["TECNICOS"]

    def get(self, request):
        familia = Family.objects.all()
        form = ImportarPlanilha()

        return render(
            request,
            "seapac/familias/importardados.html",
            {"form": form, "familia": familia},
        )

    def post(self, request):
        form = ImportarPlanilha(request.POST, request.FILES)

        if not form.is_valid():
            return render(
                request,
                "seapac/familias/importardados.html",
                {"form": form},
            )

        arq = request.FILES["arquivo"]
        dataFrame = pd.read_excel(arq)

        campo_nome = verificarCampos(
            dataFrame, ["Nome Completo", "Nome", "Nome do Titular"]
        )
        campo_contato = verificarCampos(dataFrame, ["Telefone", "Celular", "Contato"])
        campo_municipio = verificarCampos(dataFrame, ["Município", "Municipio"])

        grupo, _ = Group.objects.get_or_create(name="AGRICULTORES")

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Credenciais"
        ws.append(["Nome do Titular", "Contato", "Senha"])

        indice_nome = dataFrame.columns.get_loc(campo_nome)
        indice_contato = dataFrame.columns.get_loc(campo_contato)
        indice_municipio = dataFrame.columns.get_loc(campo_municipio)
        indice_comunidade = dataFrame.columns.get_loc("Comunidade")

        municipios_cache = {}
        comunidades_cache = {}

        with transaction.atomic():

            for row in dataFrame.itertuples(index=False, name=None):

                contato = normalizar_contato(row[indice_contato])
                nome_municipio = str(row[indice_municipio]).strip()
                nome_comunidade = str(row[indice_comunidade]).strip()
                nome_titular = row[indice_nome]

                # Busca ou cria o município.
                if nome_municipio not in municipios_cache:
                    municipio, _ = Municipality.objects.get_or_create(
                        nome=nome_municipio
                    )
                    municipios_cache[nome_municipio] = municipio

                municipio = municipios_cache[nome_municipio]

                chave_comunidade = (nome_comunidade, municipio.pk)

                if chave_comunidade not in comunidades_cache:
                    comunidade, _ = Community.objects.get_or_create(
                        nome_comunidade=nome_comunidade,
                        municipio=municipio,
                    )
                    comunidades_cache[chave_comunidade] = comunidade

                comunidade = comunidades_cache[chave_comunidade]

                familia, created = Family.objects.get_or_create(
                    nome_titular=nome_titular,
                    municipio=municipio,
                    defaults={
                        "contato": contato,
                        "comunidade": comunidade,
                    },
                )

                if created and familia.contato:
                    senha_temporaria = secrets.token_urlsafe(8)

                    agricultor = Agricultor.objects.create_user(
                        username=familia.contato,
                        password=senha_temporaria,
                        familia=familia,
                    )

                    agricultor.groups.add(grupo)

                    ws.append(
                        [
                            familia.nome_titular,
                            familia.contato,
                            senha_temporaria,
                        ]
                    )

        response = HttpResponse(
            content_type=(
                "application/vnd.openxmlformats-officedocument." "spreadsheetml.sheet"
            )
        )

        response["Content-Disposition"] = (
            "attachment; filename=Credenciais_temporarias_agricultores.xlsx"
        )

        wb.save(response)

        return response


@never_cache
@login_required
@group_required("TECNICOS")
def register(request):

    if request.method == "POST":
        form = FamilyForm(request.POST, request.FILES)
        if form.is_valid():

            with transaction.atomic():
                family = form.save(commit=False)
                family.save()

                senha_temporaria = secrets.token_urlsafe(8)
                agricultor = Agricultor.objects.create_user(
                    username=family.contato, password=senha_temporaria, familia=family
                )

                grupo, _ = Group.objects.get_or_create(name="AGRICULTORES")
                agricultor.groups.add(grupo)

            return render(
                request,
                "seapac/info_cadastro_agricultor.html",
                {
                    "familia": family,
                    "senha_temporaria": senha_temporaria,
                },
            )
    else:
        form = FamilyForm()
    return render(
        request,
        "seapac/familias/form.html",
        {"form": form, "title": "Cadastrar Família"},
    )


@never_cache
@login_required
@group_required("TECNICOS", "AGRICULTORES")
def detail_family(request, id):
    family = get_object_or_404(Family, id=id)
    family_renda = list(FamilyRenda.objects.filter(family=family).order_by("ano"))

    anos = []
    rendas_monetarias = []
    totais_nao_monetarios = []

    for renda in family_renda:
        renda.subsystems = FamilySubsystem.objects.filter(
            family_renda=renda
        ).select_related("subsystem")

        resultado = renda.calcular_renda()
        anos.append(renda.ano)
        rendas_monetarias.append(br_for_float(resultado["renda_total"]))

        total_qtd = 0
        for fs in renda.subsystems:
            for produto in fs.produtos_saida or []:
                for fluxo in produto.get("fluxos", []):
                    total_qtd += fluxo.get("qtd") or 0
        totais_nao_monetarios.append(total_qtd)

    grafico_nao_monetario = grafico_barrasVerticais(
        anos,
        totais_nao_monetarios,
        titulo="Valores não monetários por ano",
        ylabel="Quantidade",
        cor="#4a7c59",
    )

    grafico_monetario = grafico_barrasVerticais(
        anos,
        rendas_monetarias,
        titulo="Valores monetários por ano",
        ylabel="Valor (R$)",
        cor="#6ab04c",
        prefixo="R$",
    )

    grafico_comparativo = grafico_mix(anos, rendas_monetarias, totais_nao_monetarios)

    context = {
        "family": family,
        "title": "Detalhes da ",
        "grafico_monetario": grafico_monetario,
        "grafico_nao_monetario": grafico_nao_monetario,
        "grafico_comparativo": grafico_comparativo,
        "renda": len(family_renda),
    }
    return render(request, "seapac/familias/detail_family.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def edit_family(request, id):
    family = get_object_or_404(Family, id=id)

    if request.method == "POST":
        form = FamilyEditForm(request.POST, request.FILES, instance=family)
        if form.is_valid():
            form.save()
            return redirect("dashboard")
    else:
        form = FamilyEditForm(instance=family)
    return render(
        request, "seapac/familias/form.html", {"form": form, "title": "Editar Família"}
    )


@never_cache
@login_required
@group_required("TECNICOS")
def list_families(request):
    # level = request.GET.get("nivel")
    query = request.GET.get("q")
    subsystem_name = request.GET.get("subsystem")

    families = Family.objects.all()

    if query:
        families = families.filter(nome_titular__icontains=query)

    if subsystem_name:
        families = families.filter(
            familyrenda__familysubsystem__subsystem__nome_subsistema=subsystem_name
        ).distinct()

    paginator = Paginator(families, 4)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    page_range = paginator.get_elided_page_range(
        number=page_obj.number, on_each_side=1, on_ends=2
    )

    subsystems = Subsystem.objects.all()

    context = {
        "title": "Lista de Famílias",
        #    "nivel_selecionado": level,
        "query": query,
        "page_obj": page_obj,
        "families": page_obj,
        "subsystems": subsystems,
        "subsystem_selected": subsystem_name,
        "objeto": "familias",
        "families_list": families,
        "page_range": page_range,
    }
    return render(request, "seapac/familias/list_families.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def delete_family(request, id):
    family = get_object_or_404(Family, id=id)
    family.delete()
    messages.success(
        request, f'A família "{family.get_nome_familia}" foi excluída com sucesso!'
    )
    return redirect("dashboard")


# --------------RENDA FAMILIAR--------------


@never_cache
@login_required
@group_required("TECNICOS", "AGRICULTORES")
def renda_familiar_detail(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda = get_object_or_404(FamilyRenda, family=family, ano=ano)
    resultado = renda.calcular_renda()

    context = {
        "family": family,
        "ano": ano,
        "produtos": resultado["produtos"],
        "total_receita": resultado["total_receita"],
        "total_custo": resultado["total_custo"],
        "renda_total": resultado["renda_total"],
        "total_receita_potencial": resultado["total_receita_potencial"],
        "renda_total_potencial": resultado["renda_total_potencial"],
        "title": f"Renda da ",
        "diferenca": resultado["diferenca"],
    }
    return render(request, "seapac/familias/renda_familiar_detail.html", context)


# --------------CRUD PROJETOS (COMPLETO)------------------
@never_cache
@login_required
@group_required("TECNICOS")
def list_projects(request):
    status = request.GET.get("status")
    query = request.GET.get("q")

    projects = Project.objects.all()
    if status:
        projects = projects.filter(status=status)
    if query:
        projects = projects.filter(nome_projeto__icontains=query)

    paginator = Paginator(projects, 3)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        "query": query,
        "page_obj": page_obj,
        "projects": page_obj,
        "objeto": "projetos",
        "status": status,
    }
    return render(request, "seapac/projetos/projects.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def create_projects(request):
    if request.method == "POST":
        form = ProjectForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect("list_projects")
    else:
        form = ProjectForm()

    return render(
        request,
        "seapac/projetos/projects_form.html",
        {"form": form, "title": "Cadastrar Projeto"},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def edit_projects(request, pk):
    projetos = get_object_or_404(Project, pk=pk)

    if request.method == "POST":
        form = ProjectEditForm(request.POST, instance=projetos)
        if form.is_valid():
            form.save()
            return redirect("detail_projects", pk=projetos.pk)
    else:
        form = ProjectEditForm(instance=projetos)

    return render(
        request,
        "seapac/projetos/projects_form.html",
        {"form": form, "projetos": projetos, "title": "Editar Projeto"},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def detail_projects(request, pk):
    projetos = get_object_or_404(Project, pk=pk)
    context = {"projetos": projetos}
    return render(request, "seapac/projetos/projects_detail.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def delete_projects(request, pk):
    projetos = get_object_or_404(Project, pk=pk)
    projetos.delete()
    messages.success(
        request, f'O projeto "{projetos.nome_projeto}" foi excluído com sucesso!'
    )
    return redirect("list_projects")


# --------------CRUD TECNICOS (COMPLETO)--------------
@never_cache
@login_required
@group_required("TECNICOS")
def list_tecs(request):
    especialidade = request.GET.get("especialidade")
    query = request.GET.get("q")

    tecs = Technician.objects.all()
    if especialidade:
        tecs = tecs.filter(especialidade=especialidade)
    if query:
        tecs = tecs.filter(nome_tecnico__icontains=query)

    paginator = Paginator(tecs, 3)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)
    context = {
        "page_obj": page_obj,
        "tecs": page_obj,
        "objeto": "técnicos",
        "especialidade": especialidade,
    }
    return render(request, "seapac/tecnicos/tecnicos.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def create_tecs(request):
    if request.method == "POST":
        form = TechnicianForm(request.POST)
        if form.is_valid():
            tecs = form.save()
            return redirect("list_tecs")

    else:
        form = TechnicianForm()

    return render(
        request,
        "seapac/tecnicos/tecnicos_form.html",
        {"form": form, "title": "Cadastrar Técnico"},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def edit_tecs(request, pk):
    tecs = get_object_or_404(Technician, pk=pk)

    if request.method == "POST":
        form = TechnicianEditForm(request.POST, instance=tecs)
        if form.is_valid():
            form.save()
            return redirect("detail_tecs", pk=tecs.pk)
    else:
        form = TechnicianEditForm(instance=tecs)

    return render(
        request,
        "seapac/tecnicos/tecnicos_form.html",
        {"form": form, "tecs": tecs, "title": "Editar Técnico"},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def detail_tecs(request, pk):
    tecs = get_object_or_404(Technician, pk=pk)
    context = {"tecs": tecs}
    return render(request, "seapac/tecnicos/tecnicos_detail.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def delete_tecs(request, pk):
    tecs = get_object_or_404(Technician, pk=pk)
    tecs.delete()
    messages.success(request, f"Técnico {tecs.nome_tecnico} excluído com sucesso!")
    return redirect("list_tecs")


# --------------CRUD SUBSISTEMAS (COMPLETO)--------------


@never_cache
@login_required
@group_required("TECNICOS")
def list_subsystems(request):
    query = request.GET.get("q")
    subsistemas = Subsystem.objects.all()
    if query:
        subsistemas = subsistemas.filter(nome_subsistema__icontains=query)
    context = {
        "subsistemas": subsistemas,
        "title": "Lista de Subsistemas",
        "query": query,
    }
    return render(request, "seapac/subsistemas/list_subsystems.html", context)


@never_cache
@login_required
@group_required("TECNICOS", "AGRICULTORES")
def detail_subsystems(request, id):
    subsistema = get_object_or_404(Subsystem, id=id)
    context = {"subsistema": subsistema, "title": "Detalhes do Subsistema"}
    return render(request, "seapac/subsistemas/subsystem_detail.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def create_subsystems(request):
    if request.method == "POST":
        form = SubsystemForm(request.POST, request.FILES)
        if form.is_valid():

            subsystem = form.save(commit=False)
            produtos = form.cleaned_data.get("produtos_base", [])

            novos_produtos = []

            for produto in produtos:
                indice_foto = produto.get("foto_indice")

                foto = request.FILES.get(f"foto_produto_{indice_foto}")

                produto_data = {
                    "nome": produto["nome"],
                    "fluxos": produto.get("fluxos", []),
                    "foto": None,
                }

                if foto:
                    svg = converter_svg(foto)

                    nome_foto = os.path.splitext(foto.name)[0]
                    caminho = default_storage.save(
                        f"subsystem_products/{nome_foto}.svg",
                        ContentFile(svg.encode("utf-8")),
                    )

                    produto_data["foto"] = caminho

                novos_produtos.append(produto_data)

            subsystem.produtos_base = novos_produtos
            subsystem.save()
            return redirect("list_subsystems")
    else:
        form = SubsystemForm()

    return render(
        request,
        "seapac/subsistemas/subsystem_form.html",
        {"form": form, "title": "Cadastrar Subsistema"},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def edit_subsystems(request, id):
    subsistema = get_object_or_404(Subsystem, id=id)

    if request.method == "POST":
        produtos_antigos = subsistema.produtos_base or []

        form = SubsystemEditForm(request.POST, request.FILES, instance=subsistema)
        if form.is_valid():
            produtos = form.cleaned_data.get("produtos_base", [])

            print("PRODUTOS RECEBIDOS NO EDITAR:", produtos)

            novos_produtos = []

            for produto in produtos:
                indice_foto = produto.get("foto_indice")

                foto_nova = request.FILES.get(f"foto_produto_{indice_foto}")

                foto_existente = produto.get("foto")

                produto_data = {
                    "nome": produto.get("nome", ""),
                    "fluxos": produto.get("fluxos", []),
                    "foto": foto_existente,
                }

                if foto_nova:
                    svg = converter_svg(foto_nova)
                    nome_foto = os.path.splitext(foto_nova.name)[0]

                    caminho = default_storage.save(
                        f"subsystem_products/{nome_foto}.svg",
                        ContentFile(svg.encode("utf-8")),
                    )

                    produto_data["foto"] = caminho

                novos_produtos.append(produto_data)

            subsystem = form.save(commit=False)
            subsystem.produtos_base = novos_produtos

            subsystem.save()

            return redirect("list_subsystems")
    else:
        form = SubsystemEditForm(instance=subsistema)

    return render(
        request,
        "seapac/subsistemas/subsystem_form.html",
        {"title": "Editar Subsistema", "form": form, "subsistema": subsistema},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def delete_subsystems(request, id):
    subsistema = get_object_or_404(Subsystem, id=id)
    subsistema.delete()
    messages.success(
        request, f'Subsistema "{subsistema.nome_subsistema}" excluído com sucesso!'
    )
    return redirect("list_subsystems")


# --------------CRUD FLUXO+SUBSISTEMAS--------------
@never_cache
@login_required
@group_required("TECNICOS")
def flow(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda_ano = get_object_or_404(FamilyRenda, family=family, ano=ano)
    family_subsystems = FamilySubsystem.objects.filter(
        family_renda=renda_ano
    ).select_related("subsystem")
    style_mode = request.GET.get("style", "default")

    subsystems_data = []
    for family_subsystem in family_subsystems:
        subsystems_data.append(
            {
                "id": family_subsystem.subsystem.id,
                "nome_subsistema": family_subsystem.subsystem.nome_subsistema,
                "tipo": family_subsystem.subsystem.tipo,
                "produtos_saida": family_subsystem.produtos_saida,
            }
        )

    fluxos = []
    for subsystem in subsystems_data:
        nome_subsistema = subsystem["nome_subsistema"]
        for produto in subsystem["produtos_saida"]:
            nome_produto = produto["nome"]
            fluxos_do_produto = produto.get("fluxos", [])

            total_qtd = sum((f.get("qtd") or 0) for f in fluxos_do_produto)

            for fluxo in fluxos_do_produto:
                destino = fluxo.get("destino", "Mundo Externo")
                qtd = fluxo.get("qtd")
                und = fluxo.get("und", "")
                porcentagem_calc = round((qtd / total_qtd) * 100, 1) if total_qtd else 0

                rotulo_fluxo = nome_produto
                if qtd:
                    rotulo_fluxo += f" {qtd}"
                if und:
                    rotulo_fluxo += f" {und}"
                if porcentagem_calc:
                    rotulo_fluxo += f" {porcentagem_calc:.0f}%"

                fluxos.append((nome_subsistema, rotulo_fluxo, destino))

    text_list = []
    if style_mode == "notext":
        for origem, _, destino in fluxos:
            origem_corrigida = origem.replace(" ", "_")
            destino_corrigida = destino.replace(" ", "_")
            text_list.append(f"{origem_corrigida} --> {destino_corrigida}")
    else:
        for origem, produto, destino in fluxos:
            origem_corrigida = origem.replace(" ", "_")
            destino_corrigida = destino.replace(" ", "_")
            text_list.append(f"{origem_corrigida} --{produto}--> {destino_corrigida}")

    flux_count = {}
    for origem, produto, destino in fluxos:
        flux_count[origem] = flux_count.get(origem, 0) + 1

    subsystems_com_fluxo = {nome for fluxo in fluxos for nome in (fluxo[0], fluxo[2])}

    subsystems_sem_fluxo = [
        s["nome_subsistema"].replace(" ", "_")
        for s in subsystems_data
        if s["nome_subsistema"] not in subsystems_com_fluxo
    ]

    click_lines = []
    for s in subsystems_data:
        subsystem_id = s["id"]
        nome_subsistema = s["nome_subsistema"].replace(" ", "_")
        host = request.get_host()
        if ":" not in host:
            host = f"{host}:82"
        url = f"{request.scheme}://{host}{reverse('subsystem_panel', args=[family.id, subsystem_id, renda_ano.id])}"
        click_lines.append(
            f'click {nome_subsistema} href "{url}" "Abrir painel de {nome_subsistema}"'
        )

    for nome in subsystems_sem_fluxo:
        text_list.append(f"{nome}")

    def get_color_intensity(n, tipo):
        if tipo == "TS":
            if n <= 2:
                return "#b7d8f5"
            elif n <= 5:
                return "#6eb5e7"
            elif n <= 9:
                return "#3690c2"
            else:
                return "#125877"
        elif tipo == "ME":
            if n <= 2:
                return "#f7d26a"
            elif n <= 5:
                return "#f5b900"
            elif n <= 9:
                return "#c48f00"
            else:
                return "#7a5e00"
        else:
            if n <= 2:
                return "#b7f5b7"
            elif n <= 5:
                return "#6ee76e"
            elif n <= 9:
                return "#36c236"
            else:
                return "#127712"

    classDefSS = "classDef cssFlowSS stroke:#333,stroke-width:1px;"
    classDefTS = "classDef cssFlowTS stroke:#333,stroke-width:1px;"

    style_lines = []
    for s in subsystems_data:
        nome = s["nome_subsistema"].replace(" ", "_")
        tipo = s.get("tipo", "SS")
        n_fluxos = flux_count.get(s["nome_subsistema"], 0)
        fill_color = get_color_intensity(n_fluxos, tipo)
        style_lines.append(
            f"style {nome} fill:{fill_color},stroke:#333,stroke-width:1px;"
        )

    me_nodes = [
        s["nome_subsistema"].replace(" ", "_")
        for s in subsystems_data
        if s["tipo"] == "ME"
    ]
    if me_nodes:
        mundo_externo = "subgraph Mundo Externo\n"
        for node in me_nodes:
            mundo_externo += f"    {node}\n"
        mundo_externo += "end"
    else:
        mundo_externo = ""

    diagram_lines = "\n".join(text_list)
    style_lines_str = "\n".join(style_lines)
    click_lines_str = "\n".join(click_lines)

    conteudo_mermaid = f"""flowchart LR
{mundo_externo}

{classDefSS}
{classDefTS}
{diagram_lines}

{click_lines_str}

{style_lines_str}
"""

    nome = slugify(family.nome_titular)

    context = {
        "id": id,
        "family": family,
        "family_subsystems": family_subsystems,
        "style_mode": style_mode,
        "title": "Fluxo",
        "conteudo_mermaid": conteudo_mermaid,
        "ano": ano,
        "nome_familia_editado": nome,
    }
    return render(request, "seapac/flow.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def flow_list(request, id):
    current_year = currentyear()
    family = get_object_or_404(Family, id=id)
    rendas = FamilyRenda.objects.filter(family=family).order_by("-ano")
    anos = range(1993, current_year + 1)
    anos_decresc = sorted(anos, reverse=True)

    return render(
        request,
        "seapac/flowlist.html",
        {
            "family": family,
            "rendas": rendas,
            "title": "Fluxogramas da",
            "anos": anos_decresc,
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def subsystem_panel(request, family_id, subsystem_id, renda_id):
    family = get_object_or_404(Family, id=family_id)
    family_renda = get_object_or_404(FamilyRenda, family=family, id=renda_id)
    family_subsystem = get_object_or_404(
        FamilySubsystem, subsystem_id=subsystem_id, family_renda=family_renda
    )

    for produto in family_subsystem.produtos_saida:
        fluxos = produto.get("fluxos", [])
        total_qtd = sum(f.get("qtd", 0) or 0 for f in fluxos)
        for fluxo in fluxos:
            qtd = fluxo.get("qtd", 0) or 0
            fluxo["porcentagem_calc"] = (
                round((qtd / total_qtd) * 100, 2) if total_qtd else 0
            )

    if not family_subsystem.produtos_saida:
        family_subsystem.produtos_saida = family_subsystem.subsystem.produtos_base
        family_subsystem.save()

    return render(
        request,
        "seapac/subsystem_panel.html",
        {
            "subsystem": family_subsystem.subsystem,
            "family": family,
            "family_subsystem": family_subsystem,
            "title": "Painel do Subsistema",
            "type": "readonly",
            "renda_ano": family_renda,
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def new_subsystem_to_family(request, id, ano):
    current_year = currentyear()

    if not (1993 <= ano <= current_year):
        return HttpResponseBadRequest("Ano inválido")

    family = get_object_or_404(Family, id=id)

    renda_ano, criada = FamilyRenda.objects.get_or_create(family=family, ano=ano)
    if request.method == "POST":
        subsystem_choice = request.POST.getlist("subsistemas")

        subsys_vinculados_ids = set(
            FamilySubsystem.objects.filter(family_renda=renda_ano).values_list(
                "subsystem_id", flat=True
            )
        )
        subsys_selecionados_ids = set(map(int, subsystem_choice))

        for subsystem_id in subsys_selecionados_ids - subsys_vinculados_ids:
            subsystem = get_object_or_404(Subsystem, id=subsystem_id)
            renda_ano.add_subsystem_to_family(subsystem)

        FamilySubsystem.objects.filter(
            family_renda=renda_ano,
            subsystem_id__in=subsys_vinculados_ids - subsys_selecionados_ids,
        ).delete()

        return redirect("flow_list", id=family.id)

    subsys_vinculados_ids = FamilySubsystem.objects.filter(
        family_renda=renda_ano
    ).values_list("subsystem_id", flat=True)

    subsystems = Subsystem.objects.all()

    return render(
        request,
        "seapac/formflow.html",
        {
            "family": family,
            "ano": ano,
            "renda_ano": renda_ano,
            "subsystems": subsystems,
            "selected_ids": list(subsys_vinculados_ids),
            "title": "Subsistemas",
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def form_subsystem_to_family(request, id):
    current_year = currentyear()
    family = get_object_or_404(Family, id=id)
    anos = range(1993, current_year + 1)
    anos_decresc = sorted(anos, reverse=True)

    if request.method == "POST":
        subsystem_choice = request.POST.getlist("subsistemas")
        year_choice = int(request.POST.get("ano"))

        if not (1993 <= year_choice <= current_year):
            return HttpResponseBadRequest("Ano inválido")

        renda_ano, criada = FamilyRenda.objects.get_or_create(
            family=family, ano=year_choice
        )

        for subsystem_id in subsystem_choice:
            subsystem = get_object_or_404(Subsystem, id=subsystem_id)
            renda_ano.add_subsystem_to_family(subsystem)

        return redirect("flow_list", id=family.id)

    subsystems = Subsystem.objects.all()

    return render(
        request,
        "seapac/subsystem_form.html",
        {
            "family": family,
            "anos": anos_decresc,
            "subsystems": subsystems,
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def duplicate_subsystem_to_family(request, id, ano, renda_ano):
    current_year = currentyear()
    family = get_object_or_404(Family, id=id)
    rendas = FamilyRenda.objects.filter(family=family).order_by("-ano")

    if not (1993 <= ano <= current_year):
        return HttpResponseBadRequest("Ano inválido")

    new_renda_ano = FamilyRenda.objects.create(family=family, ano=ano)

    data_renda_ano = FamilyRenda.objects.get(family=family, ano=renda_ano)

    subsystems = FamilySubsystem.objects.filter(family_renda=data_renda_ano)

    for old_subsystem in subsystems:
        FamilySubsystem.objects.create(
            family_renda=new_renda_ano,
            subsystem=old_subsystem.subsystem,
            produtos_saida=old_subsystem.produtos_saida,
        )

    return render(
        request,
        "seapac/flowlist.html",
        {
            "family": family,
            "anos": range(1993, current_year + 1),
            "rendas": rendas,
            "title": "Fluxogramas da",
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def delete_subsystem_to_family(request, id, ano):
    current_year = currentyear()
    family = get_object_or_404(Family, id=id)
    renda_familia = get_object_or_404(FamilyRenda, family=family, ano=ano)
    rendas = FamilyRenda.objects.filter(family=family).order_by("-ano")

    renda_familia.delete()

    messages.success(request, f'Fluxo de "{renda_familia.ano}" excluído com sucesso!')

    return render(
        request,
        "seapac/flowlist.html",
        {
            "family": family,
            "anos": range(1993, current_year + 1),
            "rendas": rendas,
            "title": "Fuxogramas da",
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def edit_subsystem_panel(request, family_id, subsystem_id, renda_id):
    family = get_object_or_404(Family, id=family_id)
    family_renda = get_object_or_404(FamilyRenda, family=family, id=renda_id)
    family_subsystem = get_object_or_404(
        FamilySubsystem, subsystem_id=subsystem_id, family_renda=family_renda
    )

    subsystems_destino = Subsystem.objects.filter(
        familysubsystem__family_renda=family_renda
    ).distinct()

    destino_choices = [
        (s.nome_subsistema, s.nome_subsistema) for s in subsystems_destino
    ]
    destino_choices.insert(0, ("", "---------"))

    produto_choices = [(p["nome"], p["nome"]) for p in family_subsystem.produtos_saida]

    FluxoFormSet = formset_factory(
        FluxoForm, formset=BaseFluxoFormSet, extra=1, can_delete=True
    )

    if request.method == "POST":
        formset = FluxoFormSet(request.POST, prefix="fluxo")

        for form in formset:
            form.fields["nome_produto"].choices = produto_choices
            form.fields["destino"].choices = destino_choices

        if formset.is_valid():
            produtos_saida_atualizados = list(family_subsystem.produtos_saida)
            novos_fluxos = {p["nome"]: [] for p in produtos_saida_atualizados}

            for form in formset:
                if not form.cleaned_data or form.cleaned_data.get("DELETE"):
                    continue

                nome_produto = form.cleaned_data["nome_produto"]
                novos_fluxos[nome_produto].append(
                    {
                        "qtd": float(form.cleaned_data.get("qtd") or 0),
                        "custo": float(form.cleaned_data.get("custo") or 0),
                        "und": form.cleaned_data.get("und") or "",
                        "valor": float(form.cleaned_data.get("valor") or 0),
                        "valor_potencial": float(
                            form.cleaned_data.get("valor_potencial") or 0
                        ),
                        "porcentagem": float(form.cleaned_data.get("porcentagem") or 0),
                        "destino": form.cleaned_data.get("destino") or "",
                    }
                )

            for produto in produtos_saida_atualizados:
                nome = produto["nome"]
                produto["fluxos"] = novos_fluxos.get(nome, [])

            family_subsystem.produtos_saida = produtos_saida_atualizados
            family_subsystem.save()

            return redirect(
                "subsystem_panel",
                family_id=family.id,
                subsystem_id=family_subsystem.subsystem.id,
                renda_id=renda_id,
            )

    else:
        initial_data = []
        for produto in family_subsystem.produtos_saida:
            if produto["fluxos"]:
                for fluxo in produto["fluxos"]:
                    initial_data.append(
                        {
                            "nome_produto": produto["nome"],
                            "qtd": fluxo.get("qtd", ""),
                            "und": fluxo.get("und", ""),
                            "custo": fluxo.get("custo", ""),
                            "valor": fluxo.get("valor", ""),
                            "valor_potencial": fluxo.get("valor_potencial", ""),
                            "porcentagem": fluxo.get("porcentagem", ""),
                            "destino": fluxo.get("destino", ""),
                        }
                    )

        formset = FluxoFormSet(initial=initial_data, prefix="fluxo")

        for form in formset:
            form.fields["nome_produto"].choices = produto_choices
            form.fields["destino"].choices = destino_choices

    return render(
        request,
        "seapac/subsystem_panel.html",
        {
            "subsystem": family_subsystem.subsystem,
            "family": family,
            "family_subsystem": family_subsystem,
            "title": "Editar Painel do Subsistema",
            "type": "edit",
            "formset": formset,
            "renda_ano": family_renda,
        },
    )


# --------------CRUD TIMELINE--------------


@never_cache
@login_required
@group_required("TECNICOS", "AGRICULTORES")
def timeline(request, id):
    family = get_object_or_404(Family, id=id)
    timeline_events = family.timeline_events.all().order_by("data", "id")

    context = {
        "id": id,
        "family": family,
        "events": timeline_events,
        "title": "Linha do Tempo",
    }
    return render(request, "seapac/timeline/timeline.html", context)


@never_cache
@login_required
@group_required("TECNICOS")
def add_timeline(request, id):
    family = get_object_or_404(Family, id=id)
    timeline_events = family.timeline_events.all().order_by("data")

    if request.method == "POST":
        form = TimelineEventForm(request.POST)
        if form.is_valid():
            timeline_event = form.save(commit=False)
            timeline_event.family = family
            timeline_event.save()
            return redirect("timeline", id=family.id)
    else:
        form = TimelineEventForm()

    return render(
        request,
        "seapac/timeline/form_timeline.html",
        {"form": form, "title": "Adicionar Evento à Timeline", "family": family},
    )


@never_cache
@login_required
@group_required("TECNICOS")
def delete_timeline(request, id, event_id):
    family = get_object_or_404(Family, id=id)
    evento = get_object_or_404(TimelineEvent, id=event_id, family=family)

    if request.method == "POST":
        evento.delete()

    return redirect("timeline", id=id)


@never_cache
@login_required
@group_required("TECNICOS")
def edit_timeline(request, id, event_id):
    family = get_object_or_404(Family, id=id)
    event = get_object_or_404(TimelineEvent, id=event_id, family=family)
    timeline_events = family.timeline_events.all().order_by("data")

    if request.method == "POST":
        form = TimelineEventEditForm(request.POST, instance=event)
        if form.is_valid():
            form.save()
            return redirect("timeline", id=family.id)
    else:
        form = TimelineEventEditForm(instance=event)

    return render(
        request,
        "seapac/timeline/form_timeline.html",
        {
            "form": form,
            "title": "Editar Evento da Timeline",
            "family": family,
            "timeline_events": timeline_events,
            "event": event,
        },
    )


@never_cache
@login_required
@group_required("TECNICOS")
def search_timeline_event(request, id):
    family = get_object_or_404(Family, id=id)

    if request.method == "POST":
        termo = request.POST.get("termo")
        if termo:
            try:
                evento = family.timeline_events.get(titulo__icontains=termo)
                return redirect("edit_timeline", id=family.id, event_id=evento.id)
            except TimelineEvent.DoesNotExist:
                messages.error(
                    request, f"Nenhum evento encontrado com o título '{termo}'."
                )
        else:
            messages.error(request, "Por favor, digite um título para pesquisar.")

    return redirect("timeline", id=family.id)


# -------------- GERAÇÃO DE RELATÓRIOS/PDFs--------------


@login_required
@group_required("TECNICOS")
def relatorio_family_pdf(request, id):
    family = get_object_or_404(Family, id=id)
    family_renda = list(FamilyRenda.objects.filter(family=family).order_by("ano"))

    anos = []
    rendas_monetarias = []
    totais_nao_monetarios = []

    for renda in family_renda:
        renda.subsystems = FamilySubsystem.objects.filter(
            family_renda=renda
        ).select_related("subsystem")

        resultado = renda.calcular_renda()
        anos.append(renda.ano)
        rendas_monetarias.append(br_for_float(resultado["renda_total"]))

        total_qtd = 0
        for fs in renda.subsystems:
            for produto in fs.produtos_saida or []:
                for fluxo in produto.get("fluxos", []):
                    total_qtd += fluxo.get("qtd") or 0
        totais_nao_monetarios.append(total_qtd)

    grafico_nao_monetario = grafico_barrasVerticais(
        anos,
        totais_nao_monetarios,
        titulo="Valores não monetários por ano",
        ylabel="Quantidade",
        cor="#4a7c59",
    )

    grafico_monetario = grafico_barrasVerticais(
        anos,
        rendas_monetarias,
        titulo="Valores monetários por ano",
        ylabel="Valor (R$)",
        cor="#6ab04c",
        prefixo="R$",
    )

    grafico_comparativo = grafico_mix(anos, rendas_monetarias, totais_nao_monetarios)

    html_txt = render(
        request,
        "seapac/familias/pdf_familia.html",
        {
            "family": family,
            "renda_familia": family_renda,
            "grafico_monetario": grafico_monetario,
            "grafico_nao_monetario": grafico_nao_monetario,
            "grafico_comparativo": grafico_comparativo,
            "renda": len(family_renda),
        },
    ).content.decode("utf-8")

    css_path = finders.find("css/family_info_pdf.css")
    pdf = HTML(string=html_txt, base_url=request.build_absolute_uri("/")).write_pdf(
        stylesheets=[CSS(filename=css_path)]
    )

    response = HttpResponse(
        pdf,
        content_type="application/pdf",
    )
    response["Content-Disposition"] = (
        f'attachment; filename="Informações{family.nome_titular}.pdf"'
    )
    return response


@login_required
@group_required("TECNICOS")
def pdf_timeline(request, id):
    family = get_object_or_404(Family, id=id)
    eventos = TimelineEvent.objects.filter(family=family).order_by("data", "id")

    logo_relativo = finders.find("img/logo-seapac.png")
    logo_absoluto = Path(logo_relativo).resolve().as_uri()

    html_txt = render(
        request,
        "seapac/timeline/pdf_timeline.html",
        {
            "family": family,
            "events": eventos,
            "logo_path": logo_absoluto,
        },
    ).content.decode("utf-8")
    css_path = finders.find("css/pdfs/timeline_pdf.css")
    pdf = HTML(string=html_txt, base_url=request.build_absolute_uri("/")).write_pdf(
        stylesheets=[CSS(filename=css_path)]
    )

    nome = slugify(family.nome_titular)

    response = HttpResponse(
        pdf,
        content_type="application/pdf",
    )
    response["Content-Disposition"] = f'attachment; filename="timeline--{nome}.pdf"'

    return response


@login_required
@group_required("TECNICOS")
def pdf_renda(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda = get_object_or_404(FamilyRenda, family=family, ano=ano)
    resultado = renda.calcular_renda()
    logo_relativo = finders.find("img/logo-seapac.png")
    logo_absoluto = (
        Path(logo_relativo).resolve().as_uri()
    )  # Transforma em caminho absoluto e deixa no modelo uri

    contexto = {
        "family": family,
        "ano": ano,
        "produtos": resultado["produtos"],
        "total_receita": resultado["total_receita"],
        "total_custo": resultado["total_custo"],
        "renda_total": resultado["renda_total"],
        "total_receita_potencial": resultado["total_receita_potencial"],
        "renda_total_potencial": resultado["renda_total_potencial"],
        "title": f"Renda da ",
        "diferenca": resultado["diferenca"],
        "logo_path": logo_absoluto,
    }

    html_txt = render_to_string(
        "seapac/pdfs/pdf_renda.html",
        contexto,
        request=request,
    )
    css_path = finders.find("css/pdfs/renda_pdf.css")

    pdf = HTML(string=html_txt, base_url=request.build_absolute_uri("/")).write_pdf(
        stylesheets=[CSS(filename=css_path)]
    )

    nome = slugify(family.nome_titular)
    response = HttpResponse(
        pdf,
        content_type="application/pdf",
    )
    response["Content-Disposition"] = f'attachment; filename="renda--{nome}--{ano}.pdf"'
    return response


@login_required
@group_required("TECNICOS")
@xframe_options_sameorigin
def pdf_flow(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda_ano = get_object_or_404(FamilyRenda, family=family, ano=ano)
    family_subsystems = FamilySubsystem.objects.filter(
        family_renda=renda_ano
    ).select_related("subsystem")
    # style_mode = request.GET.get("style", "default")

    subsystems_data = []
    for family_subsystem in family_subsystems:
        subsystems_data.append(
            {
                "id": family_subsystem.subsystem.id,
                "nome_subsistema": family_subsystem.subsystem.nome_subsistema,
                "tipo": family_subsystem.subsystem.tipo,
                "produtos_saida": family_subsystem.produtos_saida,
            }
        )

    fluxos = []
    for subsystem in subsystems_data:
        nome_subsistema = subsystem["nome_subsistema"]
        for produto in subsystem["produtos_saida"]:
            nome_produto = produto["nome"]
            fluxos_do_produto = produto.get("fluxos", [])

            total_qtd = sum((f.get("qtd") or 0) for f in fluxos_do_produto)

            for fluxo in fluxos_do_produto:
                destino = fluxo.get("destino", "Mundo Externo")
                qtd = fluxo.get("qtd")
                und = fluxo.get("und", "")
                porcentagem_calc = round((qtd / total_qtd) * 100, 1) if total_qtd else 0

                rotulo_fluxo = nome_produto
                if qtd:
                    rotulo_fluxo += f" {qtd}"
                if und:
                    rotulo_fluxo += f" {und}"
                if porcentagem_calc:
                    rotulo_fluxo += f" {porcentagem_calc:.0f}%"

                fluxos.append((nome_subsistema, rotulo_fluxo, destino))

    text_list = []

    for origem, produto, destino in fluxos:
        origem_corrigida = origem.replace(" ", "_")
        destino_corrigida = destino.replace(" ", "_")
        text_list.append(f"{origem_corrigida} --{produto}--> {destino_corrigida}")

    flux_count = {}
    for origem, produto, destino in fluxos:
        flux_count[origem] = flux_count.get(origem, 0) + 1

    subsystems_com_fluxo = {nome for fluxo in fluxos for nome in (fluxo[0], fluxo[2])}

    subsystems_sem_fluxo = [
        s["nome_subsistema"].replace(" ", "_")
        for s in subsystems_data
        if s["nome_subsistema"] not in subsystems_com_fluxo
    ]

    click_lines = []
    for s in subsystems_data:
        subsystem_id = s["id"]
        nome_subsistema = s["nome_subsistema"].replace(" ", "_")
        host = request.get_host()
        if ":" not in host:
            host = f"{host}:82"
        url = f"{request.scheme}://{host}{reverse('subsystem_panel', args=[family.id, subsystem_id, renda_ano.id])}"
        click_lines.append(
            f'click {nome_subsistema} href "{url}" "Abrir painel de {nome_subsistema}"'
        )

    for nome in subsystems_sem_fluxo:
        text_list.append(f"{nome}")

    def get_color_intensity(n, tipo):
        if tipo == "TS":
            if n <= 2:
                return "#b7d8f5"
            elif n <= 5:
                return "#6eb5e7"
            elif n <= 9:
                return "#3690c2"
            else:
                return "#125877"
        elif tipo == "ME":
            if n <= 2:
                return "#f7d26a"
            elif n <= 5:
                return "#f5b900"
            elif n <= 9:
                return "#c48f00"
            else:
                return "#7a5e00"
        else:
            if n <= 2:
                return "#b7f5b7"
            elif n <= 5:
                return "#6ee76e"
            elif n <= 9:
                return "#36c236"
            else:
                return "#127712"

    classDefSS = "classDef cssFlowSS stroke:#333,stroke-width:1px;"
    classDefTS = "classDef cssFlowTS stroke:#333,stroke-width:1px;"

    style_lines = []
    for s in subsystems_data:
        nome = s["nome_subsistema"].replace(" ", "_")
        tipo = s.get("tipo", "SS")
        n_fluxos = flux_count.get(s["nome_subsistema"], 0)
        fill_color = get_color_intensity(n_fluxos, tipo)
        style_lines.append(
            f"style {nome} fill:{fill_color},stroke:#333,stroke-width:1px;"
        )

    me_nodes = [
        s["nome_subsistema"].replace(" ", "_")
        for s in subsystems_data
        if s["tipo"] == "ME"
    ]
    if me_nodes:
        mundo_externo = "subgraph Mundo Externo\n"
        for node in me_nodes:
            mundo_externo += f"    {node}\n"
        mundo_externo += "end"
    else:
        mundo_externo = ""

    diagram_lines = "\n".join(text_list)
    style_lines_str = "\n".join(style_lines)
    click_lines_str = "\n".join(click_lines)

    conteudo_mermaid = f"""flowchart LR
{mundo_externo}

{classDefSS}
{classDefTS}
{diagram_lines}

{click_lines_str}

{style_lines_str}
"""

    nome = slugify(family.nome_titular)

    context = {
        "id": id,
        "family": family,
        "family_subsystems": family_subsystems,
        # "style_mode": style_mode,
        "title": "Fluxo",
        "conteudo_mermaid": conteudo_mermaid,
        "ano": ano,
        "nome_familia_editado": nome,
        # "nome_tecnico": request.get_user.nome_tecnico,
    }

    return render(request, "seapac/pdfs/pdf_flow.html", context=context)


# ------------------------------------------------------------------------

# **********************************
# ***********AGRICULTORES***********
# **********************************


@never_cache
@login_required
@group_required("AGRICULTORES")
def dashboard_agricultores(request):
    family = get_object_or_404(Family, agricultor=request.user)

    context = {
        "title": "Página Inicial",
        "family": family,
    }
    return render(request, "seapac/agricultores/dashboard_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def list_flows_agricultor(request):
    family = get_object_or_404(Family, agricultor=request.user)
    rendas = FamilyRenda.objects.filter(family=family).order_by("-ano")

    context = {"title": "Fluxos", "rendas": rendas, "family": family}
    return render(request, "seapac/agricultores/list_flow_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def renda_agricultor(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda = get_object_or_404(FamilyRenda, family=family, ano=ano)
    resultado = renda.calcular_renda()

    context = {
        "family": family,
        "ano": ano,
        "total_receita": resultado["total_receita"],
        "total_custo": resultado["total_custo"],
        "renda_total": resultado["renda_total"],
        "total_receita_potencial": resultado["total_receita_potencial"],
        "renda_total_potencial": resultado["renda_total_potencial"],
        "title": f"Renda da ",
        "diferenca": resultado["diferenca"],
    }
    return render(request, "seapac/agricultores/renda_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def renda_details_agricultor(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda = get_object_or_404(FamilyRenda, family=family, ano=ano)
    resultado = renda.calcular_renda()

    context = {
        "family": family,
        "ano": ano,
        "produtos": resultado["produtos"],
        "title": f"Detalhamento da renda ",
    }
    return render(request, "seapac/agricultores/renda_details_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def flow_agricultor(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda_ano = get_object_or_404(FamilyRenda, ano=ano, family=family)
    family_subsistema = (
        FamilySubsystem.objects.filter(family_renda=renda_ano)
    ).select_related("subsystem")

    nodes = []
    edges = []
    produto_count = 0

    subsistemas = {}

    for f in family_subsistema:
        subsystem = f.subsystem
        subsistemas[subsystem.nome_subsistema] = subsystem

    for f in family_subsistema:
        subsystem = f.subsystem

        if subsystem.has_valid_photo():
            imagem_subsistema = subsystem.get_photo_url()
        elif subsystem.id == 1:
            imagem_subsistema = static(FOTO_SUBSYS.get("UFPA"))
        elif subsystem.id == 29:
            imagem_subsistema = static(FOTO_SUBSYS.get("Mercado Externo"))
        else:
            imagem_subsistema = static(
                f"img/fotos_subsistemas/{subsystem.id}/{subsystem.id}.jpg"
            )

        nodes.append(
            {
                "data": {
                    "id": f"subsystem_{subsystem.id}",
                    "label": subsystem.nome_subsistema,
                    "tipo": subsystem.tipo,
                    "imagem": imagem_subsistema,
                    "descricao": subsystem.descricao,
                }
            }
        )

    for f in family_subsistema:
        subsystem = f.subsystem
        subsystem_id = f"subsystem_{subsystem.id}"

        for produto in f.produtos_saida:

            nome_p = produto.get("nome", "Produto")
            fluxos_produto = produto.get("fluxos", [])
            fluxos_info = [
                {
                    "destino": fluxo.get("destino", "Mundo Externo"),
                    "quantidade": fluxo.get("qtd") or 0,
                    "unidade": fluxo.get("und", ""),
                }
                for fluxo in fluxos_produto
            ]

            if not fluxos_produto:
                continue

            produto_id = f"produto_{subsystem.id}_{produto_count}"

            foto_produto = produto.get("foto")

            if not foto_produto:
                for produto_base in subsystem.produtos_base:
                    if produto_base.get("nome") == nome_p:
                        foto_produto = produto_base.get("foto")
                        break

            if foto_produto:
                foto_produto = foto_produto.lstrip("/")

                if default_storage.exists(foto_produto):
                    imagem_produto = settings.MEDIA_URL + foto_produto
                else:
                    imagem_produto = static(
                        FOTOS_PRODUTOS.get(
                            nome_p, "img/subsystem_products/sem_imagem.svg"
                        )
                    )
            else:
                imagem_produto = static(
                    FOTOS_PRODUTOS.get(nome_p, "img/subsystem_products/sem_imagem.svg")
                )

            nodes.append(
                {
                    "data": {
                        "id": produto_id,
                        "label": nome_p,
                        "tipo": "produto",
                        "imagem": imagem_produto,
                        "fluxos": fluxos_info,
                    }
                }
            )

            edges.append(
                {
                    "data": {
                        "id": f"{subsystem_id}_{produto_id}",
                        "source": subsystem_id,
                        "target": produto_id,
                        "tipo": "producao",
                    }
                }
            )

            produto_count += 1

            for fluxo_count, fluxo in enumerate(fluxos_produto):
                destino = fluxo.get("destino", "Mundo Externo")
                qtd = fluxo.get("qtd") or 0
                und = fluxo.get("und", "")

                if destino in subsistemas:
                    destino_id = f"subsystem_{subsistemas[destino].id}"
                    edges.append(
                        {
                            "data": {
                                "id": (
                                    f"{produto_id}_"
                                    f"{subsistemas[destino].id}_"
                                    f"{fluxo_count}"
                                ),
                                "source": produto_id,
                                "target": destino_id,
                                "quantidade": qtd,
                                "unidade": und,
                                "tipo": "fluxo",
                            }
                        }
                    )
                else:
                    destino_n = unicodedata.normalize("NFKD", destino)
                    destino_n = "".join(
                        c for c in destino_n if not unicodedata.combining(c)
                    )
                    destino_id = "destino_" + destino_n.lower().replace(" ", "_")

                    if not any(n["data"]["id"] == destino_id for n in nodes):
                        nodes.append(
                            {
                                "data": {
                                    "id": destino_id,
                                    "label": destino,
                                    "tipo": "destino",
                                },
                            }
                        )

                    edges.append(
                        {
                            "data": {
                                "id": (
                                    f"{produto_id}_" f"{destino_id}_" f"{fluxo_count}"
                                ),
                                "source": produto_id,
                                "target": destino_id,
                                "quantidade": qtd,
                                "unidade": und,
                                "tipo": "fluxo",
                            }
                        }
                    )
    context = {
        "fluxo": {
            "nodes": nodes,
            "edges": edges,
        },
        "title": (f"Fluxo de " f"{family.nome_titular} - {ano}"),
        "family": family,
    }
    return render(request, "seapac/agricultores/flow_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def renda_agricultor(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda = get_object_or_404(FamilyRenda, family=family, ano=ano)
    resultado = renda.calcular_renda()

    renda_total = resultado["renda_total"]
    renda_potencial = resultado["renda_total_potencial"]

    renda_total = renda_total.replace(".", "").replace(",", ".")
    renda_potencial = renda_potencial.replace(".", "").replace(",", ".")

    color_result = "var(--secondary-green)"

    if float(renda_total) < 0:
        color_result = "var(--error)"

    color_result_potencial = "var(--secondary-green)"
    if float(renda_potencial) < 0:
        color_result_potencial = "var(--error)"

    context = {
        "family": family,
        "ano": ano,
        "total_receita": resultado["total_receita"],
        "total_custo": resultado["total_custo"],
        "renda_total": resultado["renda_total"],
        "total_receita_potencial": resultado["total_receita_potencial"],
        "renda_total_potencial": resultado["renda_total_potencial"],
        "title": f"Renda da ",
        "diferenca": resultado["diferenca"],
        "color_result": color_result,
        "color_result_potencial": color_result_potencial,
    }
    return render(request, "seapac/agricultores/renda_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def renda_details_agricultor(request, id, ano):
    family = get_object_or_404(Family, id=id)
    renda = get_object_or_404(FamilyRenda, family=family, ano=ano)
    resultado = renda.calcular_renda()

    context = {
        "family": family,
        "ano": ano,
        "produtos": resultado["produtos"],
        "title": f"Detalhamento da renda da",
    }
    return render(request, "seapac/agricultores/renda_details_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def subsystems_agricultor(request):
    family = get_object_or_404(Family, agricultor=request.user)
    rendas = FamilyRenda.objects.filter(family=family).order_by("-ano")

    rendas_lista = list(rendas)
    print(f"rendas_lista: \n{rendas_lista}")
    ano_recente = rendas_lista[0].ano
    print(f"\nano mais recente selecionado: \n{ano_recente}")

    family_subsystems = FamilySubsystem.objects.filter(
        family_renda=FamilyRenda.objects.filter(family=family, ano=ano_recente)[:1]
    ).select_related("subsystem")

    print(f"\nfamily_subsystems:\n{family_subsystems}")

    subsystems_data = []
    for family_subsystem in family_subsystems:
        subsystems_data.append(
            {
                "id": family_subsystem.subsystem.id,
                "nome_subsistema": family_subsystem.subsystem.nome_subsistema,
                "tipo": family_subsystem.subsystem.tipo,
            }
        )

    print(f"\nsubsystems_data: \n{subsystems_data}")

    context = {
        "family": family,
        "subsystems": subsystems_data,
        "ano": ano_recente,
        "title": "Meus subsistemas",
    }
    return render(request, "seapac/agricultores/subsistemas_agricultor.html", context)


@never_cache
@login_required
@group_required("AGRICULTORES")
def timeline_agricultor(request, agricultor_id):
    user_agricultor = get_object_or_404(Agricultor, id=agricultor_id)
    family_agricultor = get_object_or_404(Family, agricultor=user_agricultor)

    return redirect("timeline", id=family_agricultor.id)
