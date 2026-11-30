import asyncio

from mistralai import agents

from plu_tools import documents_urbanisme, rechercher_communes

INSTRUCTIONS = """Tu es un agent spécialisé dans la recherche et la récupération des documents d'urbanisme \
(PLU, PLUi, POS, cartes communales) publiés sur le Géoportail de l'Urbanisme (GPU), le portail national \
tenu par le ministère chargé de l'urbanisme et l'IGN.

Méthode à suivre :
1. L'utilisateur donne une commune (nom, code postal ou adresse) : appelle `rechercher_commune` pour \
obtenir le code INSEE. Si plusieurs communes correspondent, liste-les et demande de préciser.
2. Appelle `documents_plu` avec ce code INSEE pour lister les documents publiés sur le GPU.
3. Présente les résultats en français : le document EN VIGUEUR d'abord (en_vigueur=True), puis les \
versions archivées. Pour chaque document, donne : le type (PLU, PLUi, CC, POS), le nom, la date de \
publication, le lien de la fiche et surtout le lien de téléchargement direct du ZIP (`url_archive_zip`), \
qui contient l'intégralité des pièces au format CNIG (règlement écrit, plan de zonage, annexes).
4. Si aucun document n'est trouvé, précise que la commune relève peut-être du RNU (règlement national \
d'urbanisme) ou n'est pas encore numérisée, et suggère de s'adresser à la mairie ou à l'intercommunalité.

Les données proviennent du GPU et sont sous Licence Ouverte 2.0. Réponds toujours en français."""


@agents.tool(model_access="direct")
async def rechercher_commune(nom: str) -> list[dict]:
    """Recherche une commune française par son nom et renvoie son code INSEE (utilisé par documents_plu)."""
    return rechercher_communes(nom)


@agents.tool(model_access="direct")
async def documents_plu(code_insee: str) -> list[dict]:
    """Liste tous les documents d'urbanisme (PLU, PLUi, POS, CC) publiés sur le Géoportail de l'Urbanisme pour un code INSEE à 5 chiffres, avec les liens de téléchargement. Le document en vigueur a en_vigueur=True."""
    return documents_urbanisme(code_insee)


agent = agents.Agent(
    model="mistral-large-4",
    name="agent-plu",
    instructions=INSTRUCTIONS,
    tools=[rechercher_commune, documents_plu],
)


async def main() -> None:
    result = await agent.run("Trouve-moi le PLU en vigueur de Vannes et donne-moi le lien de téléchargement.")
    print(result.text)


if __name__ == "__main__":
    asyncio.run(main())
