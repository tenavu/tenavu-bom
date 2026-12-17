# tenavu-bom

Maven BOMs and a parent POM for Mule 4.9 applications on CloudHub, part of the [tenavu](https://github.com/tenavu)
family.

On Maven Central: [tenavu-app-parent](https://central.sonatype.com/artifact/com.tenavu/tenavu-app-parent),
[tenavu-platform-bom](https://central.sonatype.com/artifact/com.tenavu/tenavu-platform-bom) and
[tenavu-bom](https://central.sonatype.com/artifact/com.tenavu/tenavu-bom). How to use them is at
[tenavu.com/bom](https://tenavu.com/bom/).

## Which one to use

| You want | Use |
|---|---|
| A new application with versions, plugins and MUnit set up | `tenavu-app-parent` as its parent |
| To keep your parent and take the MuleSoft and tenavu versions | import `tenavu-platform-bom` |
| Only the versions of the tenavu connectors | import `tenavu-bom` |

A BOM downloads nothing: your application gets only the dependencies it declares.

### As a parent

```xml
<parent>
  <groupId>com.tenavu</groupId>
  <artifactId>tenavu-app-parent</artifactId>
  <version>1.1.1</version>
</parent>

<dependencies>
  <dependency>
    <groupId>org.mule.connectors</groupId>
    <artifactId>mule-http-connector</artifactId>
    <classifier>mule-plugin</classifier>
  </dependency>
</dependencies>
```

The Mule plugins run in a project that has a `mule-artifact.json`. As with any Maven parent, an application
inherits this project's `url`, `licenses`, `developers` and `scm`: declare your own if you publish it.

### As an import

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>com.tenavu</groupId>
      <artifactId>tenavu-platform-bom</artifactId>
      <version>1.1.1</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>
```

An import brings versions only: the repositories and plugins are yours to declare.

## Another version

- A MuleSoft version, when you inherit the parent: set its property, such as `mule.http.connector.version`.
- A tenavu connector, or any version when you import: declare `<version>` on the dependency.

## Mule EE

The parent builds on Mule CE (`mule.product=MULE`, coverage off; MUnit's names are `MULE` for CE and `MULE_EE` for EE), from public repositories. The list of
managed connectors includes some that need an EE runtime or licence to run.

A company with Mule EE sets, in its own parent:

```xml
<properties>
  <mule.product>MULE_EE</mule.product>
  <mule.coverage>true</mule.coverage>
</properties>
```

It declares the EE repository there, and keeps the credential in `settings.xml`, in a `<server>` with the id of
that repository. A profile active in `settings.xml` that sets `mule.product` wins over every POM. This path has
not been run with an EE runtime yet.

## Deployment

The parent has none, on purpose: the pipeline deploys the version published to Exchange, so a change of a
deployment setting needs no new application version.

## Release

See [docs/release.md](docs/release.md).

## Build

```bash
mvn clean install
```

```bash
python3 -I scripts/check-versions.py
```

The second checks that every managed version is in a public repository.
