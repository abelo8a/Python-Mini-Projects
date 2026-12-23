unit Unit1;

{$MODE Delphi}

interface

uses
  LCLIntf, LCLType, LMessages, Messages, SysUtils, Classes, Graphics, Controls, Forms, Dialogs,
  StdCtrls, Spin, Menus, ExtCtrls, ComCtrls;

type
  TForm1 = class(TForm)
    gbPrincipal: TGroupBox;
    gbNacimiento: TGroupBox;
    lblAnioNac: TLabel;
    lblMesNac: TLabel;
    lblDiaNac: TLabel;
    seAnioNac: TSpinEdit;
    cbMesNac: TComboBox;
    cbDiaNac: TComboBox;
    gbActual: TGroupBox;
    lblAnioAct: TLabel;
    lblMesAct: TLabel;
    lblDiaAct: TLabel;
    seAnioAct: TSpinEdit;
    cbMesAct: TComboBox;
    cbDiaAct: TComboBox;
    gbBotones: TGroupBox;
    btnCalcular: TButton;
    btnNuevo: TButton;
    btnSalir: TButton;
    gbResultados: TGroupBox;
    sbEstado: TStatusBar;
    lblFechaActual: TLabel;
    lblDiasVividos: TLabel;
    lblEdadDesglosada: TLabel;
    MainMenu1: TMainMenu;
    Archivo1: TMenuItem;
    NuevoCalculo1: TMenuItem;
    Salir1: TMenuItem;
    Acercade1: TMenuItem;
    N1: TMenuItem;
    lblHoras: TLabel;
    lblMinutos: TLabel;
    procedure FormCreate(Sender: TObject);
    procedure btnSalirClick(Sender: TObject);
    procedure cbMesNacExit(Sender: TObject);
    procedure seAnioNacExit(Sender: TObject);
    procedure cbMesActExit(Sender: TObject);
    procedure seAnioActExit(Sender: TObject);
    procedure btnCalcularClick(Sender: TObject);
    procedure btnNuevoClick(Sender: TObject);
    procedure NuevoCalculo1Click(Sender: TObject);
    procedure Salir1Click(Sender: TObject);
  private
    procedure ActualizarDias(cbMes: TComboBox; seAnio: TSpinEdit; cbDia: TComboBox);
  public
  end;

var
  Form1: TForm1;
  c, c2, res, sum, sum2, sum3, an, aa, cy, sdias, tot: integer;
  hr, min: longint;

implementation

{$R *.lfm}

procedure TForm1.ActualizarDias(cbMes: TComboBox; seAnio: TSpinEdit; cbDia: TComboBox);
var
  i, maxDias, bisiesto: integer;
begin
  if cbMes.Text = '' then Exit;

  if (cbMes.Text = 'ENERO') or (cbMes.Text = 'MARZO') or (cbMes.Text = 'MAYO') or
     (cbMes.Text = 'JULIO') or (cbMes.Text = 'AGOSTO') or (cbMes.Text = 'OCTUBRE') or
     (cbMes.Text = 'DICIEMBRE') then
    maxDias := 31
  else if (cbMes.Text = 'ABRIL') or (cbMes.Text = 'JUNIO') or
          (cbMes.Text = 'SEPTIEMBRE') or (cbMes.Text = 'NOVIEMBRE') then
    maxDias := 30
  else if cbMes.Text = 'FEBRERO' then
  begin
    bisiesto := StrToIntDef(seAnio.Text, 2000) mod 4;
    if bisiesto = 0 then
      maxDias := 29
    else
      maxDias := 28;
  end
  else
    Exit;

  cbDia.Clear;
  for i := 1 to maxDias do
    cbDia.Items.Add(IntToStr(i));
end;

procedure TForm1.FormCreate(Sender: TObject);
const
  NombresMeses: array[1..12] of string = (
    'ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO',
    'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE'
  );
var
  Present: TDateTime;
  Year, Month, Day: Word;
begin
  seAnioNac.Text := '1983';
  Present := Now;
  DecodeDate(Present, Year, Month, Day);

  seAnioAct.Text := IntToStr(Year);
  cbMesAct.Text := NombresMeses[Month];
  lblFechaActual.Caption := IntToStr(Day) + ' DE ' + cbMesAct.Text + ' DEL ' + IntToStr(Year);

  cbMesNac.Text := 'JULIO';
  ActualizarDias(cbMesNac, seAnioNac, cbDiaNac);
  ActualizarDias(cbMesAct, seAnioAct, cbDiaAct);
  cbDiaAct.Text := IntToStr(Day);
end;

procedure TForm1.btnSalirClick(Sender: TObject);
begin
  Application.Terminate;
end;

procedure TForm1.cbMesNacExit(Sender: TObject);
begin
  ActualizarDias(cbMesNac, seAnioNac, cbDiaNac);
end;

procedure TForm1.seAnioNacExit(Sender: TObject);
begin
  ActualizarDias(cbMesNac, seAnioNac, cbDiaNac);
end;

procedure TForm1.cbMesActExit(Sender: TObject);
begin
  ActualizarDias(cbMesAct, seAnioAct, cbDiaAct);
end;

procedure TForm1.seAnioActExit(Sender: TObject);
begin
  ActualizarDias(cbMesAct, seAnioAct, cbDiaAct);
end;
procedure TForm1.btnCalcularClick(Sender: TObject);
const
  NombresMeses: array[1..12] of string = (
    'ENERO', 'FEBRERO', 'MARZO', 'ABRIL', 'MAYO', 'JUNIO',
    'JULIO', 'AGOSTO', 'SEPTIEMBRE', 'OCTUBRE', 'NOVIEMBRE', 'DICIEMBRE'
  );
  DiasAcumNormal: array[1..12] of integer = (0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334);
  DiasAcumBisiesto: array[1..12] of integer = (0, 31, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335);
  DiasMesNormal: array[1..12] of integer = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31);
  DiasMesBisiesto: array[1..12] of integer = (31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31);
var
  i, idxMesNac, idxMesAct, diaNac, diaAct, anioNac, anioAct: integer;
begin
  res := 0;
  sum := 0;
  sum2 := 0;
  sum3 := 0;
  cy := 0;
  sdias := 0;
  tot := 0;

  anioNac := StrToInt(seAnioNac.Text);
  anioAct := StrToInt(seAnioAct.Text);
  diaNac := StrToInt(cbDiaNac.Text);
  diaAct := StrToInt(cbDiaAct.Text);

  idxMesNac := 1;
  idxMesAct := 1;
  for i := 1 to 12 do
  begin
    if cbMesNac.Text = NombresMeses[i] then idxMesNac := i;
    if cbMesAct.Text = NombresMeses[i] then idxMesAct := i;
  end;

  if anioNac = anioAct then
  begin
    c := anioNac mod 4;
    res := diaAct - diaNac;
    if c = 0 then
      sum2 := (DiasAcumBisiesto[idxMesAct] - DiasAcumBisiesto[idxMesNac]) + res
    else
      sum2 := (DiasAcumNormal[idxMesAct] - DiasAcumNormal[idxMesNac]) + res;

    tot := sum2;
    lblDiasVividos.Caption := 'Dias Vividos: ' + IntToStr(tot);

    if ((c = 0) and (sum2 = 366)) or ((c <> 0) and (sum2 = 365)) then
      lblEdadDesglosada.Caption := 'Exactamente 1 Año'
    else
      lblEdadDesglosada.Caption := '0 Años con ' + IntToStr(sum2) + ' Dias';

    hr := sum2 * 24;
    min := hr * 60;
  end
  else
  begin
    c := anioNac mod 4;
    if c = 0 then
    begin
      sum := (DiasMesBisiesto[idxMesNac] - diaNac) + (366 - DiasAcumBisiesto[idxMesNac] - DiasMesBisiesto[idxMesNac]);
      sum2 := DiasAcumBisiesto[idxMesAct] + diaAct;
    end
    else
    begin
      sum := (DiasMesNormal[idxMesNac] - diaNac) + (365 - DiasAcumNormal[idxMesNac] - DiasMesNormal[idxMesNac]);
      sum2 := DiasAcumNormal[idxMesAct] + diaAct;
    end;

    an := anioNac + 1;
    aa := anioAct - 1;
    while an <= aa do
    begin
      cy := cy + 1;
      if (an mod 4) = 0 then
        sum3 := sum3 + 366
      else
        sum3 := sum3 + 365;
      an := an + 1;
    end;

    tot := sum + sum2 + sum3;
    sdias := sum + sum2;
    c := sdias mod 365;
    c2 := sdias div 365;
    cy := cy + c2;

    lblDiasVividos.Caption := 'Dias Vividos: ' + IntToStr(tot);
    lblEdadDesglosada.Caption := IntToStr(cy) + ' Años con ' + IntToStr(c) + ' Dias';
    hr := tot * 24;
    min := hr * 60;
  end;

  lblHoras.Caption := 'Horas: ' + IntToStr(hr);
  lblMinutos.Caption := 'Minutos: ' + IntToStr(min);

  lblDiasVividos.Visible := True;
  lblEdadDesglosada.Visible := True;
  lblHoras.Visible := True;
  lblMinutos.Visible := True;
end;

procedure TForm1.btnNuevoClick(Sender: TObject);
begin
  res := 0;
  sum := 0;
  sum2 := 0;
  sum3 := 0;
  cy := 0;
  sdias := 0;
  tot := 0;
  seAnioNac.SetFocus;
  lblDiasVividos.Visible := False;
  lblEdadDesglosada.Visible := False;
  lblHoras.Visible := False;
  lblMinutos.Visible := False;
end;

procedure TForm1.NuevoCalculo1Click(Sender: TObject);
begin
  btnNuevoClick(Sender);
end;

procedure TForm1.Salir1Click(Sender: TObject);
begin
  Application.Terminate;
end;

end.
